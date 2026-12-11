from datetime import datetime, timedelta, timezone

from .schemas import EvidenceImport

# Deliberately synthetic and isolated from official TikTok data.
FIXTURE_ITEMS = [
    ("desk-fan", "Compact desk fan", "Refresh small spaces", "A warm workspace", "Compact tabletop design", "Home & living", 549, 12, [96, 92, 94, 82, 82], "Close-up reveal"),
    ("travel-organizer", "Travel cable organizer", "Tidy your carry-on", "Tangled cables on the move", "Multiple zip compartments", "Travel", 329, 10, [89, 88, 89, 79, 80], "Problem & solution"),
    ("phone-stand", "Foldable phone stand", "Hands-free desk setup", "Phone lying flat on the desk", "Foldable base", "Tech accessories", 249, 11, [86, 80, 85, 77, 77], "Feature showcase"),
    ("drawer-dividers", "Drawer dividers", "Reset a cluttered drawer", "Small items shifting in drawers", "Four removable dividers", "Home & living", 399, 8, [78, 81, 81, 67, 73], "Before & after"),
]


def sample_evidence():
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    candidates = []
    for index, (key, name, topic, problem, fact, category, price, commission, scores, style) in enumerate(FIXTURE_ITEMS):
        candidates.append(dict(
            product_id=f"demo-{key}", title=name, topic=topic, problem=problem, verified_fact=fact,
            seller="Sample catalog", category=category, price=price, commission_rate=commission,
            in_stock=True, eligible=True, source_label="Development fixture",
            **dict(zip(("video", "product", "creative", "affiliate", "competition"), scores)),
            evidence=[
                dict(
                    id=f"sample-{index + 1}-{source + 1}", creator=f"Sample studio {source + 1}",
                    observed_at=today - timedelta(days=source + 1),
                    observation=f"Illustrative {style.lower()} using a clear first-frame subject and an early reveal.",
                    views=54_000 - index * 8500 - source * 2130, traffic="unknown", format=style,
                )
                for source in range(2)
            ],
        ))
    return EvidenceImport(candidates=candidates)
