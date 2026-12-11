import json
import logging
import os
import shutil
import subprocess
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
from sqlalchemy import select, update

from .config import ASSETS, Session
from .models import Account, Blueprint, Job, now, uid
from .workflow import record, validate_blueprint

log = logging.getLogger(__name__)
WIDTH, HEIGHT, FPS = 1080, 1920, 30
MAX_ATTEMPTS = 3
FIXTURE_IMAGE = Path(__file__).with_name("assets") / "demo-desk-fan.jpg"


def command(*args, timeout=180):
    return subprocess.run(args, capture_output=True, text=True, check=True, timeout=timeout)


def font(size):
    for candidate in (
        os.getenv("VIDEO_FONT"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ):
        if candidate and Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


def make_slide(source, frame, sample, output):
    image = ImageOps.fit(source, (WIDTH, HEIGHT), method=Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(image, "RGBA")
    draw.rounded_rectangle((66, 144, 952, 335), radius=34, fill=(12, 13, 21, 225))
    face = font(54)
    lines = [""]
    for word in frame["text"].split():
        next_line = f"{lines[-1]} {word}".strip()
        if draw.textlength(next_line, font=face) > 775 and lines[-1]:
            lines.append(word)
        else:
            lines[-1] = next_line
    if len(lines) > 3 or max(draw.textlength(line, font=face) for line in lines) > 775:
        raise ValueError("A text overlay does not fit within the supported safe area.")
    for index, line in enumerate(lines):
        draw.text((104, 239 + (index - (len(lines) - 1) / 2) * 55), line, anchor="lm", font=face, fill="white")
    label = "Development sample" if sample else "Affiliate product"
    face = font(34)
    draw.rounded_rectangle((78, 1515, 126 + draw.textlength(label, font=face), 1578), radius=28, fill=(12, 13, 21, 225))
    draw.text((102, 1546), label, anchor="lm", font=face, fill="white")
    image.save(output, "JPEG", quality=94)


def render(image_path, blueprint, destination):
    with tempfile.TemporaryDirectory(prefix="render-", dir=ASSETS) as temp:
        folder = Path(temp)
        args = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-filter_complex_threads", "2"]
        filters = []
        with Image.open(image_path) as source:
            source = ImageOps.exif_transpose(source).convert("RGB")
            for index, scene in enumerate(blueprint["frames"]):
                filename = folder / f"scene-{index}.jpg"
                make_slide(source, scene, blueprint["source"] == "fixture", filename)
                args.extend(("-i", str(filename)))
                frames = (scene["end"] - scene["start"]) * FPS
                zoom = {"push in": f"1.02+0.04*on/{frames}", "hold": "1.025", "pull out": f"1.06-0.04*on/{frames}"}[scene["motion"]]
                filters.append(
                    f"[{index}:v]scale=1620:2880,zoompan=z='{zoom}':"
                    f"x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},setsar=1[v{index}]"
                )
        total = len(filters)
        filters.append("".join(f"[v{i}]" for i in range(total)) + f"concat=n={total}:v=1:a=0[out]")
        args.extend((
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-filter_complex", ";".join(filters), "-map", "[out]", "-map", f"{total}:a",
            "-t", str(blueprint["duration"]), "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-preset", "veryfast", "-threads", "4", "-crf", "22", "-c:a", "aac",
            "-movflags", "+faststart", str(folder / "video.mp4"),
        ))
        started = datetime.now(timezone.utc)
        command(*args)
        qa = inspect_media(folder / "video.mp4")
        qa["production_seconds"] = round((datetime.now(timezone.utc) - started).total_seconds(), 1)
        qa["filter_graph"] = ";".join(filters)
        if not qa["passed"]:
            return qa
        shutil.move(folder / "video.mp4", destination)
        shutil.copyfile(folder / "scene-0.jpg", destination.with_suffix(".jpg"))
        return qa


def inspect_media(path):
    response = command("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path))
    data = json.loads(response.stdout)
    video = next((stream for stream in data["streams"] if stream["codec_type"] == "video"), {})
    audio = next((stream for stream in data["streams"] if stream["codec_type"] == "audio"), {})
    duration = float(data["format"]["duration"])
    decoder = command(
        "ffmpeg", "-nostdin", "-v", "info", "-xerror", "-i", str(path),
        "-map", "0:v:0", "-vf", "blackdetect=d=0.35:pix_th=0.08", "-f", "null", "-", timeout=45,
    )
    conditions = {
        "container": "mp4" in data["format"]["format_name"].split(","),
        "video_codec": video.get("codec_name") == "h264",
        "audio_codec": audio.get("codec_name") == "aac",
        "resolution": (video.get("width"), video.get("height")) == (WIDTH, HEIGHT),
        "frame_rate": video.get("avg_frame_rate") == "30/1",
        "duration": 10 <= duration <= 15,
        "decode": decoder.returncode == 0,
        "black_frames": "black_start:" not in decoder.stderr,
    }
    return {"passed": all(conditions.values()), "checks": conditions, "width": WIDTH, "height": HEIGHT, "fps": FPS, "duration": duration, "bytes": path.stat().st_size}


def claim_job():
    with Session.begin() as db:
        current = now()
        expired = (Job.status == "rendering") & (Job.lease_until < current)
        db.execute(update(Job).where(expired, Job.attempts >= MAX_ATTEMPTS).values(
            status="failed", progress=0, result={"error": "Render expired after three attempts."}, updated=current,
        ))
        db.execute(update(Job).where(expired, Job.attempts < MAX_ATTEMPTS).values(status="queued", progress=0, updated=current))
        candidate = db.scalar(
            select(Job.id).join(Account, Account.id == Job.account_id)
            .where(Job.status == "queued", Account.autopilot != "paused").order_by(Job.created, Job.id).limit(1)
        )
        if candidate is None:
            return None
        token = uid()
        locked = db.execute(update(Job).where(Job.id == candidate, Job.status == "queued").values(
            status="rendering", progress=10, attempt=token, attempts=Job.attempts + 1, updated=current,
            lease_until=(datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat(timespec="seconds"),
        ))
        if not locked.rowcount:
            return None
        return candidate, token


def process_next():
    claimed = claim_job()
    if not claimed:
        return
    job_id, token = claimed
    filename = f"{job_id}-{token}.mp4"
    output = ASSETS / filename
    try:
        with Session.begin() as db:
            job = db.get(Job, job_id)
            account, blueprint = db.get(Account, job.account_id), db.get(Blueprint, job.blueprint_id)
            if blueprint.status != "approved":
                raise ValueError("The blueprint must be approved.")
            validate_blueprint(db, account, blueprint)
            image = FIXTURE_IMAGE if job.source_image == "fixture:demo-desk-fan" else ASSETS / job.source_image
            spec = blueprint.data
            record(db, account.id, "Production", f"Rendering {spec['title']}.")
        result = render(image, spec, output)
        status = "ready" if result["passed"] else "failed"
    except Exception as exc:
        log.warning("Render %s failed (%s)", job_id, type(exc).__name__)
        reason = getattr(exc, "detail", None)
        if isinstance(exc, (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired)):
            reason = "FFmpeg, FFprobe or the source image failed. Check the worker and source asset before retrying."
        elif isinstance(exc, ValueError):
            reason = str(exc)
        status = "failed"
        result = {"error": reason or "The render could not be completed."}
    with Session.begin() as db:
        job = db.get(Job, job_id)
        completed = db.execute(update(Job).where(Job.id == job_id, Job.status == "rendering", Job.attempt == token).values(
            status=status, filename=filename if status == "ready" else None, progress=100 if status == "ready" else 0,
            result=result, updated=now(), lease_until=None,
        ))
        if completed.rowcount:
            message = "Slideshow passed technical QA and is ready for review." if status == "ready" else result.get("error", "Slideshow failed technical QA.")
            record(db, job.account_id, "Quality assurance", message, "success" if status == "ready" else "error")
        else:
            output.unlink(missing_ok=True)
            output.with_suffix(".jpg").unlink(missing_ok=True)
