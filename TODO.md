# AI-Tomatic Tok — Development checklist

**Research. Create. Publish. Earn.** · Version 1.0

Autonomous TikTok Affiliate Intelligence & Production Platform

## Local baseline

The checklist below follows the original product brief. See [README.md](README.md) for startup, report formats, and the current workflow.

The local implementation uses Next.js and FastAPI. Both the native SQLite runtime and the Docker PostgreSQL, Redis, Celery and Beat runtime produced a QA-passed development slideshow. Evidence is imported or loaded from labeled local fixtures. The seller connection tests and ranking snapshot client are available for authorized account validation.

## Next development milestones

1. Verify Sulit Live TV authorization and the four Philippine bestseller feeds, then map the returned schemas into evidence rankings.
2. Integrate live affiliate eligibility and product assets, authorized reference video analysis, and the configured self-hosted media generation providers.
3. Verify the account’s shoppable publishing, creator consent, and product-anchor workflow.
4. Add live performance and commission reconciliation, controlled learning, deployment monitoring and recovery, and measure sustained daily throughput.

## 01. MASTER OBJECTIVE

- [ ] Build a reusable, account-independent TikTok automation platform.
- [ ] Use Sulit Live TV as the initial connected affiliate account.
- [x] Allow account configuration without modifying source code.
- [ ] Use official TikTok APIs as the primary data source.
- [ ] Implement intelligence-first content production.
- [ ] Discover commercially successful topics and viral content.
- [ ] Analyze successful competitors, products and creative patterns.
- [ ] Select affiliate products based on measurable market evidence.
- [ ] Generate evidence-backed video production blueprints.
- [ ] Produce up to 20 unique videos daily.
- [ ] Target 600 videos per 30-day production cycle.
- [x] Maintain 10–15 seconds per video.
- [ ] Use self-hosted AI generation infrastructure.
- [ ] Support realistic product videos and animated slideshows.
- [ ] Use English-only content and optional English voice-over.
- [x] Maintain zero paid advertising expenditure.
- [ ] Automate authorized publishing and affiliate tracking.
- [ ] Continuously optimize based on actual commercial performance.

## 02. TECHNOLOGY STACK

FRONTEND
- Next.js
- TypeScript
- Tailwind CSS
- Shadcn/UI
- Lucide Icons
- Recharts
- Responsive mobile-first layout

BACKEND
- Python
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic

DATABASE
- PostgreSQL
- pgvector
- Redis

AUTOMATION
- Celery Workers
- Celery Beat Scheduler
- Event-driven workflow orchestrator
- Persistent job queue

AI ENGINE
- Ollama-compatible LLM endpoint
- Configurable multimodal Vision LLM
- Self-hosted image generation endpoint
- Self-hosted video generation endpoint
- Optional self-hosted English TTS

MEDIA PROCESSING
- FFmpeg
- FFprobe
- Pillow
- OpenCV

INFRASTRUCTURE
- Docker Compose
- MinIO or local object storage
- Caddy reverse proxy
- Prometheus
- Grafana

## 03. PROJECT INITIALIZATION

- [x] Create ai-tomatic-tok repository.
- [x] Initialize frontend application.
- [x] Initialize backend application.
- [x] Initialize PostgreSQL database.
- [x] Initialize Redis service.
- [x] Initialize Celery worker services.
- [x] Initialize media storage.
- [x] Create Docker Compose configuration.
- [x] Create environment configuration template.
- [x] Implement database migrations.
- [ ] Implement centralized application logging.
- [ ] Implement structured error handling.
- [x] Implement health-check endpoints.
- [x] Implement persistent application configuration.
- [x] Configure authentication and session management.
- [x] Configure encrypted credential storage.
- [ ] Create development and production environments.

## 04. RESPONSIVE TIKTOK-INSPIRED UI

DESIGN SYSTEM

- [x] Use modern TikTok-inspired visual language.
- [x] Use dark and light themes.
- [x] Default to premium dark mode.
- [ ] Primary background: #0B0B0F.
- [ ] Secondary background: #16161C.
- [ ] Primary accent: #25F4EE.
- [ ] Secondary accent: #FE2C55.
- [ ] Primary text: #FFFFFF.
- [ ] Secondary text: #A1A1AA.
- [ ] Use rounded cards and subtle borders.
- [ ] Implement smooth micro-animations.
- [x] Implement responsive desktop sidebar.
- [x] Implement mobile bottom navigation.
- [x] Implement loading skeletons.
- [x] Implement empty states.
- [x] Implement notifications and toast messages.
- [ ] Implement real-time progress indicators.
- [ ] Avoid unnecessary visual clutter.

MAIN NAVIGATION

- [ ] Dashboard
- [ ] Intelligence
- [ ] Viral Explorer
- [ ] Products
- [ ] Competitors
- [ ] Blueprints
- [ ] Production Studio
- [ ] Publishing Queue
- [ ] Published Videos
- [ ] Orders
- [ ] Commissions
- [ ] Analytics
- [ ] Automation
- [ ] Activity Logs
- [ ] Settings

## 05. DASHBOARD

- [ ] Display connected TikTok account.
- [ ] Display profile avatar and username.
- [ ] Display connection status.
- [ ] Display affiliate eligibility status.
- [ ] Display account publishing limits.
- [ ] Display Creator Health Rating when accessible.
- [ ] Display daily production target.
- [ ] Display completed videos.
- [ ] Display queued videos.
- [ ] Display published videos.
- [ ] Display failed jobs.
- [ ] Display trending opportunities.
- [ ] Display active affiliate products.
- [ ] Display total views.
- [ ] Display product clicks.
- [ ] Display paid orders.
- [ ] Display pending commissions.
- [ ] Display settled commissions.
- [ ] Display monthly earnings target.
- [ ] Display earnings performance charts.
- [ ] Display live automation activity.
- [x] Display current pipeline stage.

PRIMARY CONTROLS

- [x] Start Autopilot.
- [x] Pause Autopilot.
- [x] Resume Autopilot.
- [x] Stop Autopilot.
- [x] Run Intelligence Now.
- [x] Generate Approved Videos.
- [x] Open Publishing Queue.
- [x] Refresh Analytics.

## 06. ACCOUNT AND CREDENTIAL SETTINGS

Do not hardcode account-specific credentials.

TIKTOK ACCOUNT CONFIGURATION

- [ ] Account display name input.
    Placeholder: Sulit Live TV

- [ ] TikTok username input.
    Placeholder: @yourusername

- [ ] TikTok profile URL input.
    Placeholder: https://www.tiktok.com/@yourusername

- [ ] Affiliate Showcase URL input.
    Placeholder:
    https://vt.tiktok.com/ZS95cmsqWSLnU-zixRJ/

- [ ] Country / market selector.
    Default: Philippines

- [ ] Account type selector.
    Options:
    - Affiliate Creator
    - Seller
    - Authorized Seller and Creator

TIKTOK SHOP API CONFIGURATION

- [ ] API Base URL input.
    Default: https://open-api.tiktokglobalshop.com

- [ ] App Key input.
- [ ] App Secret password input.
- [x] Client Key input, where applicable.
- [x] Client Secret password input, where applicable.
- [ ] OAuth Redirect URI input.
- [ ] Seller Authorization configuration.
- [ ] Creator Authorization configuration.
- [ ] Access Token field for authorized developer testing.
- [ ] Refresh Token field for authorized developer testing.
- [ ] Shop ID input.
- [ ] Shop Cipher input.
- [ ] Creator ID input.
- [ ] API Version selector.

CREDENTIAL CONTROLS

- [ ] Connect TikTok Account button.
- [ ] Authorize Seller button.
- [ ] Authorize Creator button.
- [ ] Test Connection button.
- [ ] Test API Permissions button.
- [ ] Refresh Authorization button.
- [ ] Disconnect Account button.
- [ ] Save Configuration button.

- [ ] Prefer OAuth over manually entered tokens.
- [x] Encrypt secrets at rest.
- [x] Mask secret input fields.
- [ ] Prevent secrets from appearing in frontend logs.
- [ ] Automatically renew expiring tokens.
- [ ] Display granted API permissions.
- [ ] Display credential expiration status.
- [ ] Display last successful connection time.
- [x] Support additional accounts without code changes.

## 07. SELF-HOSTED AI PROVIDER SETTINGS

LLM PROVIDER

- [ ] Provider name input.
- [ ] LLM Base URL input.
    Example: http://127.0.0.1:11434

- [ ] API key input, if required.
- [ ] Model selector.
- [ ] Automatic model discovery.
- [ ] Context window configuration.
- [ ] Temperature configuration.
- [ ] Maximum output token configuration.
- [ ] Test LLM Connection button.

VISION AI PROVIDER

- [ ] Vision endpoint URL input.
- [ ] Vision model selector.
- [ ] Frame sampling configuration.
- [ ] Maximum video analysis duration.
- [ ] Test Vision Connection button.

IMAGE GENERATION PROVIDER

- [ ] Image generation endpoint input.
- [ ] Image generation model selector.
- [ ] Resolution configuration.
- [ ] Generation parameter configuration.
- [ ] Test Image Generation button.

VIDEO GENERATION PROVIDER

- [ ] Video generation endpoint input.
- [ ] Video generation model selector.
- [ ] Text-to-video support configuration.
- [ ] Image-to-video support configuration.
- [ ] Maximum generation duration.
- [ ] Concurrent GPU job configuration.
- [ ] Job timeout configuration.
- [ ] Test Video Generation button.

TTS PROVIDER

- [ ] Enable or disable voice-over.
- [ ] TTS endpoint input.
- [ ] English voice selector.
- [ ] Speech speed configuration.
- [ ] Test Voice button.

## 08. OFFICIAL TIKTOK API INTEGRATION

- [ ] Implement TikTok Shop API client.
- [x] Implement official request-signing algorithm.
- [ ] Implement timestamp validation.
- [ ] Implement seller OAuth.
- [ ] Implement creator OAuth.
- [ ] Implement automatic token refresh.
- [ ] Implement pagination.
- [ ] Implement API rate-limit handling.
- [x] Implement exponential backoff.
- [x] Implement request timeout handling.
- [ ] Implement API response validation.
- [ ] Implement structured API error logging.
- [ ] Implement permission-aware endpoint routing.
- [ ] Implement API capability registry.

BESTSELLERS API CANDIDATE ENDPOINTS

GET /analytics/202511/products/bestselling
GET /analytics/202511/videos/bestselling
GET /analytics/202511/creators/bestselling
GET /analytics/202511/lives/bestselling

- [x] Validate endpoints against current official documentation.
- [ ] Test each endpoint using authorized PH credentials.
- [ ] Test supported ranking periods.
- [ ] Retrieve daily rankings.
- [ ] Retrieve seven-day rankings.
- [ ] Retrieve thirty-day rankings.
- [ ] Retrieve available product categories.
- [ ] Retrieve available video metadata.
- [ ] Retrieve available creator metadata.
- [ ] Retrieve available GMV ranges.
- [ ] Store endpoint availability and granted scopes.
- [ ] Disable unsupported endpoints automatically.
- [ ] Never fabricate unavailable response fields.

- [ ] Implement authorized affiliate product discovery.
- [ ] Implement authorized Showcase integration.
- [ ] Implement authorized shoppable video publishing.
- [ ] Implement publishing status retrieval.
- [ ] Implement authorized affiliate order retrieval.
- [ ] Implement authorized commission retrieval.

FALLBACK POLICY

- [ ] Prioritize official TikTok APIs.
- [ ] Support official report import for unavailable analytics.
- [x] Support manual reference ingestion where necessary.
- [x] Support manual publishing when API publishing is unavailable.
- [x] Do not require FastMoss or Kalodata for the initial MVP.
- [x] Do not implement rate-limit or authorization bypasses.

## 09. DATABASE ARCHITECTURE

- [x] Create accounts table.
- [x] Create encrypted_credentials table.
- [ ] Create provider_configurations table.
- [x] Create api_capabilities table.
- [ ] Create api_requests table.
- [x] Create raw_api_snapshots table.
- [ ] Create market_snapshots table.
- [ ] Create trending_topics table.
- [ ] Create competitor_creators table.
- [ ] Create competitor_shops table.
- [ ] Create reference_videos table.
- [ ] Create video_metric_snapshots table.
- [ ] Create reference_video_analysis table.
- [ ] Create creative_patterns table.
- [ ] Create creative_pattern_embeddings table.
- [ ] Create products table.
- [ ] Create product_metric_snapshots table.
- [ ] Create affiliate_products table.
- [x] Create opportunity_rankings table.
- [ ] Create evidence_reports table.
- [x] Create production_blueprints table.
- [ ] Create generation_prompts table.
- [x] Create generation_jobs table.
- [x] Create generated_assets table.
- [ ] Create quality_assurance_reports table.
- [ ] Create publishing_queue table.
- [ ] Create published_videos table.
- [x] Create performance_snapshots table.
- [x] Create affiliate_orders table.
- [ ] Create affiliate_commissions table.
- [ ] Create payout_records table.
- [ ] Create automation_runs table.
- [x] Create activity_logs table.
- [ ] Create system_configuration table.

DATABASE REQUIREMENTS

- [ ] Preserve original API responses.
- [ ] Preserve historical ranking snapshots.
- [ ] Store source identifiers and timestamps.
- [ ] Store metric verification status.
- [ ] Store observed versus inferred information separately.
- [ ] Implement foreign-key relationships.
- [ ] Implement unique constraints and deduplication.
- [ ] Implement idempotent database operations.
- [ ] Implement indexing for analytical queries.
- [ ] Implement vector similarity search.
- [ ] Implement automated database backups.

## 10. AGENT 01 — MARKET INTELLIGENCE

ROLE:
Senior Market Research Analyst.

OBJECTIVE:
Discover commercially successful TikTok topics before
selecting affiliate products or producing videos.

- [ ] Retrieve bestselling product rankings.
- [ ] Retrieve bestselling video rankings.
- [ ] Retrieve bestselling creator rankings.
- [ ] Retrieve available shop performance data.
- [ ] Analyze category-level demand.
- [ ] Analyze available search trends.
- [ ] Analyze market momentum.
- [ ] Compare 1-day, 7-day and 30-day rankings.
- [ ] Detect emerging commercial topics.
- [ ] Detect sustained commercial topics.
- [ ] Detect declining opportunities.
- [ ] Identify repeated customer problems.
- [ ] Identify recurring audience interests.
- [ ] Identify commercially successful content themes.
- [ ] Identify market saturation where measurable.
- [ ] Generate daily Market Intelligence Report.

OUTPUT:
- Ranked commercial topics.
- Supporting source references.
- Market evidence.
- Demand confidence.
- Trend direction.
- Data availability report.

## 11. AGENT 02 — VIRAL CONTENT INTELLIGENCE

ROLE:
Senior Viral Content Researcher and Multimodal Analyst.

OBJECTIVE:
Determine which creative patterns are associated with
successful organic reach and commercial performance.

- [ ] Retrieve bestselling video references.
- [ ] Analyze up to 200 candidate videos per daily research run.
- [ ] Select up to 50 promising reference videos.
- [ ] Retrieve authorized video playback or media access.
- [ ] Extract representative video frames.
- [ ] Analyze video metadata.
- [ ] Analyze available captions and transcripts.
- [ ] Analyze available engagement metrics.
- [ ] Analyze views-to-followers ratio when available.
- [ ] Calculate share rate when data is available.
- [ ] Calculate view growth across historical snapshots.
- [ ] Calculate commercial performance relative to views.
- [ ] Analyze available buying-intent comments.
- [ ] Identify organic, paid or unknown traffic classification.
- [ ] Compare high-performing and low-performing videos.
- [ ] Identify repeated patterns across unrelated creators.

MULTIMODAL CREATIVE ANALYSIS

- [ ] Analyze first frame.
- [ ] Analyze first-second visual hook.
- [ ] Analyze first three seconds.
- [ ] Analyze storytelling structure.
- [ ] Analyze emotional triggers.
- [ ] Analyze customer problem presentation.
- [ ] Analyze product reveal timing.
- [ ] Analyze product demonstration style.
- [ ] Analyze camera positioning.
- [ ] Analyze camera movements.
- [ ] Analyze lighting style.
- [ ] Analyze framing and composition.
- [ ] Analyze editing rhythm.
- [ ] Analyze transitions.
- [ ] Analyze text overlays.
- [ ] Analyze sound effects.
- [ ] Analyze music usage.
- [ ] Analyze narration style.
- [ ] Analyze video duration.
- [ ] Analyze call-to-action placement.
- [ ] Analyze loop and replay characteristics.
- [ ] Analyze realistic visual presentation.

OUTPUT:
- Reference video evidence packet.
- Timestamped creative breakdown.
- Winning creative patterns.
- Comparative performance report.
- Evidence confidence score.

IMPORTANT:
Do not treat bestseller ranking as automatic proof of
organic virality. Separate observations from hypotheses.

## 12. AGENT 03 — COMBINED RANKING INTELLIGENCE

ROLE:
Senior Commercial Intelligence and Data Analyst.

OBJECTIVE:
Combine video, product, creator and affiliate evidence into
one unified opportunity ranking.

- [ ] Join video rankings with product data.
- [ ] Join creator rankings with video data.
- [ ] Join product rankings with affiliate availability.
- [ ] Compare performance across historical snapshots.
- [ ] Normalize metrics across product categories.
- [ ] Evaluate trend momentum.
- [ ] Evaluate commercial demand.
- [ ] Evaluate creative effectiveness.
- [ ] Evaluate affiliate profitability.
- [ ] Evaluate competitive opportunity.
- [ ] Evaluate data freshness.
- [ ] Evaluate evidence completeness.
- [ ] Apply uncertainty penalties for missing data.
- [ ] Prevent low-confidence opportunities from passing.

INITIAL UNIFIED OPPORTUNITY SCORE

30% - Video Performance
25% - Product Performance
20% - Creative Effectiveness
15% - Affiliate Profitability
10% - Competitive Opportunity

- [x] Make scoring weights configurable.
- [ ] Calibrate weights using actual account performance.
- [x] Maintain separate evidence confidence score.
- [x] Never represent heuristic scores as viral probabilities.
- [ ] Generate ranked daily opportunity list.
- [x] Store scoring calculations for auditing.

## 13. AGENT 04 — AFFILIATE PRODUCT INTELLIGENCE

ROLE:
Senior Affiliate Product Strategist.

OBJECTIVE:
Select products that fit commercially successful topics
and creative patterns.

- [ ] Receive ranked commercial opportunities.
- [ ] Discover matching TikTok Shop products.
- [ ] Identify available affiliate sellers.
- [ ] Filter Open Collaboration products.
- [ ] Exclude products requiring unavailable seller approval.
- [ ] Verify affiliate eligibility.
- [ ] Verify product availability.
- [ ] Verify seller and product identifiers.
- [ ] Retrieve current price.
- [ ] Retrieve available commission rate.
- [ ] Retrieve stock information.
- [ ] Retrieve available sales information.
- [ ] Retrieve verified product specifications.
- [ ] Retrieve permitted product images.
- [ ] Retrieve permitted product videos.
- [ ] Evaluate product visual demonstrability.
- [ ] Evaluate suitability for 10–15-second content.
- [ ] Evaluate expected commission per order.
- [ ] Compare equivalent products from different sellers.
- [ ] Evaluate available refund and cancellation information.
- [ ] Select commercially promising products.
- [ ] Retrieve official affiliate links or product anchors.
- [ ] Add eligible products to Showcase where authorized.

PRODUCT SELECTION MUST FOLLOW:

Viral Pattern
    -> Commercial Topic
    -> Audience Problem
    -> Product Compatibility
    -> Affiliate Eligibility
    -> Commission Opportunity
    -> Final Product Selection

- [ ] Do not select products randomly.
- [ ] Do not select products solely by commission percentage.
- [ ] Require evidence-backed creative compatibility.
- [ ] Select approximately five strong products per daily cycle.
- [ ] Reduce selection count if evidence is insufficient.

## 14. AGENT 05 — CREATIVE DIRECTOR

ROLE:
Senior Commercial Video Director and Performance Creative
Strategist.

OBJECTIVE:
Convert verified market intelligence into original,
high-potential commercial video concepts.

- [ ] Receive selected product.
- [ ] Receive winning creative patterns.
- [ ] Receive reference video analysis.
- [ ] Receive commercial topic.
- [ ] Receive target audience profile.
- [ ] Receive verified product specifications.
- [ ] Receive purchase-intent evidence.
- [ ] Generate multiple original creative concepts.
- [ ] Generate compelling first-frame concepts.
- [ ] Generate original hooks.
- [ ] Generate visual storytelling angles.
- [ ] Generate realistic product demonstrations.
- [ ] Generate clear customer benefit presentation.
- [ ] Generate appropriate call to action.
- [ ] Generate English captions.
- [ ] Generate optional English narration.
- [ ] Generate relevant hashtags.
- [ ] Generate commercial disclosure requirements.
- [ ] Produce up to 40 candidate concepts daily.
- [ ] Rank creative concepts before production.

SUPPORTED CREATIVE TYPES

- [ ] Realistic product demonstration.
- [ ] POV product discovery.
- [ ] Problem and solution.
- [ ] Product close-up.
- [ ] Everyday lifestyle demonstration.
- [ ] Product unboxing using genuine footage or clearly
    presented illustrative visuals.
- [ ] Before and after using substantiated evidence.
- [ ] Product feature showcase.
- [ ] Product photography slideshow.
- [ ] Animated product slideshow.
- [ ] Cinematic product showcase.
- [ ] Hands-only demonstration using accurate product assets.
- [ ] No-narration visual storytelling.
- [ ] Text-overlay storytelling.
- [ ] Verified product comparison.
- [ ] Short seamless-loop creative.

- [ ] Avoid fake testimonials.
- [ ] Avoid fabricated customer experiences.
- [ ] Avoid unsupported product claims.
- [ ] Avoid copying competitor videos.
- [ ] Avoid repetitive low-value promotional content.

## 15. AGENT 06 — VIDEO PRODUCTION BLUEPRINT

ROLE:
Senior Storyboard Producer and AI Video Prompt Engineer.

OBJECTIVE:
Convert approved creative concepts into executable,
timestamp-based video production specifications.

- [x] Generate unique blueprint ID.
- [ ] Attach selected product ID.
- [ ] Attach seller information.
- [ ] Attach eligible affiliate product anchor.
- [ ] Attach source reference video IDs.
- [ ] Attach reference video URLs where available.
- [ ] Attach ranking snapshot IDs.
- [ ] Attach source retrieval timestamps.
- [ ] Attach historical performance evidence.
- [ ] Attach creative pattern references.
- [ ] Attach commercial topic.
- [ ] Attach target audience.
- [ ] Attach marketing angle.
- [ ] Attach creative rationale.
- [ ] Attach evidence confidence score.
- [x] Generate timestamped scene breakdown.
- [ ] Generate first-frame image prompt.
- [ ] Generate scene-specific image prompts.
- [ ] Generate text-to-video prompts.
- [ ] Generate image-to-video prompts.
- [ ] Generate negative prompts.
- [ ] Generate camera movement instructions.
- [ ] Generate lighting instructions.
- [ ] Generate product consistency instructions.
- [ ] Generate text overlay instructions.
- [ ] Generate audio instructions.
- [ ] Generate optional English narration.
- [ ] Generate subtitle timing.
- [ ] Generate FFmpeg editing instructions.
- [x] Generate publishing caption.
- [ ] Generate hashtags.
- [ ] Generate disclosure settings.

DEFAULT VIDEO SPECIFICATIONS

Duration: 10–15 seconds
Aspect Ratio: 9:16
Resolution: 1080 × 1920
Frame Rate: 30 FPS
Video Codec: H.264
Audio Codec: AAC
Container: MP4
Language: English
Voice-over: Optional
Visual Style: Realistic
Advertising Budget: Zero

DEFAULT STORYLINE STRUCTURE

00–02 seconds:
- Attention-grabbing first frame.
- Strong visual hook.

02–05 seconds:
- Introduce customer problem or product opportunity.

05–11 seconds:
- Demonstrate verified product benefits.

11–15 seconds:
- Present product clearly.
- Deliver appropriate call to action.

- [ ] Allow storyline timing to vary based on research evidence.
- [ ] Do not force every video into an identical template.
- [ ] Optimize for short-form viewing and commercial relevance.

## 16. AGENT 07 — EVIDENCE AND PRODUCTION VALIDATOR

ROLE:
Senior Creative QA Analyst and Production Gatekeeper.

OBJECTIVE:
Prevent weak or unsupported concepts from consuming
GPU resources, rendering time and LLM tokens.

- [ ] Verify reference video identifiers.
- [ ] Verify source availability.
- [ ] Verify source timestamps.
- [ ] Verify performance evidence.
- [ ] Verify commercial topic relevance.
- [ ] Verify selected product compatibility.
- [ ] Verify affiliate eligibility.
- [ ] Verify product specifications.
- [ ] Verify proposed storyline.
- [ ] Verify originality.
- [ ] Verify content variation.
- [ ] Verify product claim accuracy.
- [ ] Verify evidence confidence.
- [ ] Verify expected production resource requirements.
- [ ] Reject unsupported concepts.
- [ ] Request concept revision where appropriate.
- [ ] Approve up to 20 strongest concepts daily.
- [ ] Reduce production volume when evidence is insufficient.

MASTER PRODUCTION GATE

IF:
    Evidence is insufficient
    OR product is ineligible
    OR concept is excessively similar
    OR product claims are unsupported
    OR creative potential is inadequately justified

THEN:
    REJECT OR REVISE
    DO NOT START GPU GENERATION

ELSE:
    APPROVE BLUEPRINT
    START PRODUCTION JOB

MASTER RULE:
NO EVIDENCE = NO PRODUCTION.

## 17. ORCHESTRATOR ENGINE

- [ ] Implement central AI workflow orchestrator.
- [ ] Manage execution of all seven specialized agents.
- [ ] Execute agents according to dependency graph.
- [ ] Support asynchronous research jobs.
- [ ] Support parallel independent analytical tasks.
- [ ] Maintain persistent workflow state.
- [ ] Implement stage-by-stage execution tracking.
- [ ] Implement configurable agent system prompts.
- [ ] Implement structured JSON outputs.
- [ ] Validate agent outputs against schemas.
- [ ] Implement agent retry policies.
- [ ] Implement timeout handling.
- [ ] Implement checkpoint recovery.
- [ ] Implement manual restart from failed stage.
- [ ] Implement resource-aware scheduling.
- [ ] Implement duplicate job prevention.
- [ ] Implement agent execution logging.
- [ ] Track LLM token consumption.
- [ ] Track inference duration.
- [ ] Track GPU utilization.
- [ ] Track production success and failure rates.

WORKFLOW:

MARKET INTELLIGENCE
    -> VIRAL INTELLIGENCE
    -> COMBINED RANKING
    -> AFFILIATE PRODUCT MATCHING
    -> CREATIVE DIRECTOR
    -> PRODUCTION BLUEPRINT
    -> EVIDENCE VALIDATOR
    -> MEDIA GENERATION
    -> POST-PRODUCTION
    -> FINAL QA
    -> PUBLISHING
    -> PERFORMANCE TRACKING
    -> CONTINUOUS LEARNING

## 18. SELF-HOSTED VIDEO PRODUCTION ENGINE

- [ ] Connect configured image generation endpoint.
- [ ] Connect configured video generation endpoint.
- [ ] Connect configured optional TTS endpoint.
- [ ] Benchmark existing GPU infrastructure.
- [ ] Calculate sustainable daily throughput.
- [x] Implement persistent rendering queue.
- [ ] Implement configurable concurrent rendering.
- [ ] Implement GPU memory monitoring.
- [ ] Implement resource-aware job scheduling.
- [ ] Generate product-consistent reference images.
- [ ] Generate realistic video scenes.
- [ ] Generate image-to-video sequences.
- [ ] Generate text-to-video sequences where appropriate.
- [x] Generate animated product slideshows.
- [x] Implement Ken Burns camera movement.
- [ ] Implement realistic zoom and pan effects.
- [ ] Implement image sequence transitions.
- [ ] Preserve verified product shape and appearance.
- [ ] Preserve product color and branding.
- [ ] Maintain visual continuity between scenes.
- [ ] Generate optional English voice-over.
- [ ] Use permitted background music and sound effects.
- [ ] Save intermediate generated assets.
- [ ] Save generation prompts and parameters.
- [ ] Implement failed generation recovery.
- [ ] Implement automatic retry with resource limits.
- [ ] Support 20 approved daily video production jobs.

## 19. FFMPEG POST-PRODUCTION

- [ ] Normalize all input media.
- [ ] Assemble generated scenes.
- [x] Assemble image slideshows.
- [ ] Apply approved scene transitions.
- [x] Apply camera movement effects.
- [ ] Add optional English narration.
- [ ] Add permitted background audio.
- [ ] Add sound effects.
- [ ] Generate English subtitles.
- [ ] Add dynamic text overlays.
- [ ] Respect TikTok interface safe zones.
- [ ] Normalize audio levels.
- [x] Validate video duration.
- [x] Convert to vertical 9:16 format.
- [x] Export at 1080 × 1920 resolution.
- [x] Export at 30 FPS.
- [x] Encode using H.264 and AAC.
- [x] Enable fast-start MP4 playback.
- [ ] Generate preview thumbnail.
- [x] Generate first-frame thumbnail.
- [ ] Generate low-resolution preview.
- [x] Store final production asset.
- [ ] Store FFmpeg command and rendering metadata.
- [x] Calculate output file size.
- [x] Calculate total production duration.

## 20. FINAL VIDEO QUALITY ASSURANCE

- [x] Validate MP4 container.
- [x] Validate supported video codec.
- [x] Validate audio codec.
- [x] Validate aspect ratio.
- [x] Validate resolution.
- [x] Validate duration.
- [x] Validate frame rate.
- [x] Detect black frames.
- [x] Detect corrupted frames.
- [ ] Detect frozen frames where unintended.
- [ ] Detect excessive visual artifacts.
- [ ] Detect product geometry distortion.
- [ ] Detect incorrect branding.
- [ ] Detect unsupported product demonstrations.
- [ ] Validate subtitle accuracy.
- [ ] Validate English language requirement.
- [ ] Validate text safe zones.
- [ ] Validate audio clipping.
- [ ] Validate audio/video synchronization.
- [ ] Detect duplicate videos using perceptual hashing.
- [ ] Detect excessive semantic similarity.
- [ ] Verify originality against reference content.
- [ ] Apply required AI-generated content disclosures.
- [ ] Apply required affiliate and commercial disclosures.
- [ ] Revalidate affiliate product availability.
- [ ] Revalidate product pricing and commission.
- [x] Generate final QA report.
- [ ] Reject or regenerate failed outputs.
- [ ] Move approved assets to publishing queue.

## 21. PRODUCTION STUDIO UI

- [ ] Create TikTok-style vertical video preview holder.
- [ ] Use responsive 9:16 preview container.
- [x] Display actual generated video.
- [ ] Display product imagery before generation.
- [ ] Display skeleton placeholder during rendering.
- [ ] Display generation progress.
- [ ] Display current rendering stage.
- [ ] Display estimated remaining stages.
- [x] Display duration and resolution.
- [ ] Display connected account avatar.
- [ ] Display configurable username.
- [x] Display generated caption.
- [ ] Display hashtags.
- [ ] Display simulated TikTok engagement controls.
- [ ] Display simulated yellow shopping basket.
- [ ] Clearly identify simulated controls in preview mode.
- [ ] Display selected affiliate product card.
- [ ] Display price and commission rate.
- [ ] Display commercial topic.
- [ ] Display blueprint evidence score.
- [ ] Display reference videos.
- [ ] Display full generation prompts.
- [x] Display storyboard timeline.
- [ ] Display production logs.

STUDIO CONTROLS

- [ ] Play / Pause.
- [ ] Mute / Unmute.
- [ ] Fullscreen Preview.
- [ ] View Production Blueprint.
- [ ] View Research Evidence.
- [ ] View Affiliate Product.
- [ ] Edit Caption.
- [ ] Edit Storyline.
- [ ] Regenerate Scene.
- [ ] Regenerate Entire Video.
- [x] Download MP4.
- [ ] Approve Video.
- [ ] Reject Video.
- [ ] Add to Publishing Queue.

## 22. VIRAL EXPLORER UI

- [ ] Create vertical reference video feed.
- [ ] Create responsive TikTok-inspired video cards.
- [ ] Display authorized reference video previews.
- [ ] Display source video URL.
- [ ] Display creator profile information.
- [ ] Display publication date.
- [ ] Display product information.
- [ ] Display available view count.
- [ ] Display available likes.
- [ ] Display available shares.
- [ ] Display available comments.
- [ ] Display GMV range.
- [ ] Display sales ranking.
- [ ] Display traffic classification.
- [ ] Display evidence confidence.
- [ ] Display historical ranking changes.
- [ ] Display AI-generated creative analysis.
- [ ] Display timestamped scene breakdown.
- [ ] Display extracted creative patterns.
- [ ] Display corresponding affiliate opportunities.

FILTERS

- [ ] Country.
- [ ] Product category.
- [ ] Ranking period.
- [ ] Commercial performance.
- [ ] View growth.
- [ ] Engagement.
- [ ] Video duration.
- [ ] Creator.
- [ ] Creative format.
- [ ] Organic / Paid / Unknown.
- [ ] Evidence confidence.

## 23. PRODUCT EXPLORER UI

- [ ] Display ranked affiliate products.
- [ ] Display product thumbnail.
- [ ] Display product title.
- [ ] Display seller name.
- [ ] Display price.
- [ ] Display available commission rate.
- [ ] Display estimated commission per unit.
- [ ] Display stock status.
- [ ] Display collaboration status.
- [ ] Display affiliate eligibility.
- [ ] Display sales ranking.
- [ ] Display trend momentum.
- [ ] Display combined opportunity score.
- [ ] Display supporting viral video references.
- [ ] Display matching commercial topics.
- [ ] Display creative opportunities.
- [ ] Display product selection rationale.
- [ ] Compare equivalent products across sellers.

PRODUCT ACTIONS

- [ ] View Product.
- [ ] View Seller.
- [ ] View Supporting Evidence.
- [ ] Open Affiliate Link.
- [ ] Add to Showcase where authorized.
- [ ] Generate Creative Concepts.
- [ ] Generate Production Blueprint.
- [ ] Approve Product.
- [ ] Exclude Product.

## 24. PUBLISHING ENGINE

- [ ] Implement official authorized video uploading workflow.
- [ ] Implement shoppable video publishing integration.
- [ ] Retrieve eligible affiliate product identifier.
- [ ] Attach correct product anchor.
- [ ] Apply video caption.
- [ ] Apply relevant hashtags.
- [ ] Apply required commercial disclosures.
- [ ] Apply required AI-generated content labels.
- [ ] Validate connected account.
- [ ] Validate access token.
- [ ] Validate publishing permissions.
- [ ] Retrieve applicable posting limits.
- [ ] Validate media specifications.
- [ ] Validate product eligibility before upload.
- [ ] Support scheduled publishing where authorized.
- [ ] Support required creator review and consent.
- [ ] Prevent unauthorized unattended publishing.
- [ ] Implement duplicate publishing prevention.
- [ ] Implement upload progress tracking.
- [ ] Implement publishing status polling.
- [ ] Implement retry for transient failures.
- [ ] Prevent duplicate posts after ambiguous API responses.
- [ ] Save returned publishing identifier.
- [ ] Save published TikTok video ID.
- [ ] Save published video URL.
- [ ] Verify successful publication.
- [ ] Verify product anchor attachment where accessible.
- [ ] Store publication timestamp.
- [ ] Store API publishing response.

FALLBACK MODE

- [x] Export ready-to-upload MP4.
- [x] Export caption and hashtags.
- [ ] Display exact affiliate product information.
- [x] Provide official TikTok upload handoff.
- [x] Allow manual publication confirmation.
- [x] Store manually confirmed video URL.

## 25. PUBLISHING QUEUE UI

- [ ] Create calendar view.
- [x] Create list view.
- [ ] Create vertical video preview.
- [ ] Display scheduled publishing time.
- [ ] Display selected TikTok account.
- [ ] Display product attachment.
- [ ] Display caption.
- [ ] Display upload progress.
- [ ] Display publication status.
- [ ] Display publishing errors.
- [ ] Display daily posting allowance.
- [ ] Display remaining posting capacity.
- [ ] Display account restrictions.

JOB STATES

- DRAFT
- RESEARCHING
- BLUEPRINT_GENERATED
- APPROVED
- RENDERING
- POST_PROCESSING
- QA_VALIDATION
- READY_TO_PUBLISH
- AWAITING_CREATOR_APPROVAL
- SCHEDULED
- UPLOADING
- PROCESSING
- PUBLISHED
- FAILED
- REJECTED
- PAUSED

QUEUE CONTROLS

- [ ] Publish Now.
- [ ] Schedule Publication.
- [ ] Reschedule.
- [ ] Pause Job.
- [ ] Resume Job.
- [ ] Retry Failed Job.
- [ ] Cancel Job.
- [x] Download Video.
- [x] Open Published Video.

## 26. AFFILIATE ORDERS AND COMMISSION TRACKING

- [ ] Retrieve authorized affiliate orders.
- [ ] Retrieve available order identifiers.
- [ ] Retrieve associated product identifiers.
- [ ] Retrieve associated video identifiers where available.
- [ ] Retrieve attributed sales values.
- [ ] Retrieve commission rates.
- [ ] Retrieve estimated commissions.
- [ ] Retrieve pending commissions.
- [ ] Retrieve settled commissions.
- [ ] Retrieve cancelled orders.
- [ ] Retrieve refunded orders.
- [ ] Retrieve payout records where authorized.
- [ ] Support official CSV report import.
- [ ] Reconcile duplicate order records.
- [ ] Reconcile commission adjustments.
- [ ] Track settlement delays.
- [x] Separate estimated income from actual settled income.
- [ ] Separate GMV from affiliate earnings.
- [ ] Separate gross commissions from operational expenses.
- [ ] Track actual withdrawals where data is available.

COMMISSION FLOW

Viewer Watches Video
    -> Viewer Clicks Product Basket
    -> Viewer Places Order
    -> TikTok Attributes Eligible Sale
    -> Seller Processes Order
    -> Customer Receives Product
    -> Applicable Settlement Period
    -> Commission Settles
    -> Available for Withdrawal

- [ ] Treat official TikTok records as financial source of truth.

## 27. PERFORMANCE ANALYTICS ENGINE

- [ ] Track published video views.
- [ ] Track available watch-time metrics.
- [ ] Track available completion rates.
- [ ] Track available retention metrics.
- [ ] Track available shares.
- [ ] Track available likes.
- [ ] Track available comments.
- [ ] Track available saves.
- [ ] Track product impressions.
- [ ] Track product clicks.
- [ ] Track attributed orders.
- [ ] Track GMV.
- [ ] Track estimated commissions.
- [ ] Track settled commissions.
- [ ] Track refund and cancellation rates.
- [ ] Track generation cost.
- [ ] Track electricity and infrastructure cost estimates.
- [ ] Track production time.
- [ ] Track earnings per video.
- [ ] Track earnings per product.
- [ ] Track earnings per creative pattern.
- [ ] Track earnings per commercial topic.
- [ ] Track earnings per published video format.
- [ ] Track revenue per production hour.
- [ ] Calculate product click-through rate.
- [ ] Calculate purchase conversion rate.
- [ ] Calculate commission per 1,000 organic views.

PRIMARY BUSINESS KPI

Settled Affiliate Commission
---------------------------- × 1,000
Verified Organic Views

- [ ] Display unknown attribution separately.
- [ ] Do not classify unknown traffic as confirmed organic.
- [ ] Provide daily, weekly and monthly reports.
- [x] Provide configurable monthly commission target.
- [x] Default monthly target: USD 5,000.
- [x] Track progress toward target without guaranteeing earnings.

## 28. CONTINUOUS LEARNING ENGINE

- [ ] Associate published videos with original blueprints.
- [ ] Associate blueprints with source research evidence.
- [ ] Compare predicted scores against actual performance.
- [ ] Identify consistently successful creative patterns.
- [ ] Identify high-converting commercial topics.
- [ ] Identify high-converting products.
- [ ] Identify successful hooks.
- [ ] Identify successful video durations.
- [ ] Identify successful storytelling structures.
- [ ] Identify successful slideshow formats.
- [ ] Compare narrated versus non-narrated videos.
- [ ] Compare realistic video versus slideshow performance.
- [ ] Compare publishing time performance.
- [ ] Identify viral videos with weak commercial performance.
- [ ] Identify low-view videos with strong conversion.
- [ ] Identify underperforming products.
- [ ] Identify declining creative patterns.
- [ ] Update opportunity scoring weights.
- [ ] Update creative pattern knowledge base.
- [ ] Update product prioritization.
- [ ] Update creative generation prompts.
- [ ] Implement controlled A/B testing.
- [ ] Reserve production capacity for validated new experiments.
- [ ] Avoid scaling based on insufficient sample sizes.
- [ ] Avoid repetitive content generation.
- [ ] Preserve historical model and scoring versions.

FEEDBACK LOOP

Actual Performance
    -> Evidence Reconciliation
    -> Creative Pattern Evaluation
    -> Product Evaluation
    -> Scoring Calibration
    -> Improved Research
    -> Improved Blueprint
    -> Improved Production

## 29. AUTOMATION SCHEDULER

DEFAULT DAILY CONFIGURATION

Timezone: Asia/Manila
Daily Research Target: 200 candidate videos
Detailed Reference Analysis: Up to 50 videos
Daily Product Target: Approximately 5 products
Daily Creative Concepts: Up to 40
Daily Approved Production: Up to 20 videos
Video Duration: 10–15 seconds
Monthly Production Capacity: 600 videos

- [x] Implement configurable daily research schedule.
- [ ] Implement automatic ranking snapshot retrieval.
- [ ] Implement automatic reference analysis.
- [ ] Implement automatic commercial topic discovery.
- [ ] Implement automatic combined opportunity ranking.
- [ ] Implement automatic affiliate product matching.
- [ ] Implement automatic creative concept generation.
- [ ] Implement automatic blueprint generation.
- [ ] Implement automatic evidence validation.
- [ ] Implement automatic media generation.
- [ ] Implement automatic FFmpeg post-production.
- [ ] Implement automatic final QA.
- [ ] Implement automatic publishing queue population.
- [ ] Implement authorized scheduled publishing.
- [ ] Implement periodic analytics synchronization.
- [ ] Implement daily commission reconciliation.
- [ ] Implement continuous learning updates.
- [ ] Implement publishing-limit-aware production planning.
- [x] Implement maximum queue backlog configuration.
- [ ] Implement automatic production pause when queue is full.
- [ ] Implement automatic resumption when capacity is available.

SINGLE-CLICK AUTOPILOT

Start Autopilot
    -> Validate Credentials
    -> Validate API Capabilities
    -> Validate AI Providers
    -> Validate GPU Resources
    -> Discover Commercial Topics
    -> Analyze Viral References
    -> Combine Rankings
    -> Select Affiliate Products
    -> Generate Creative Concepts
    -> Generate Production Blueprints
    -> Validate Evidence
    -> Generate Videos
    -> Render Final Assets
    -> Validate Quality
    -> Queue Approved Videos
    -> Authorized Publishing
    -> Track Orders
    -> Track Commissions
    -> Optimize Future Production
    -> Repeat According to Schedule

## 30. TESTING AND VALIDATION

- [x] Test database connectivity.
- [x] Test Redis connectivity.
- [x] Test worker connectivity.
- [x] Test scheduler execution.
- [x] Test credential encryption.
- [ ] Test OAuth authorization.
- [ ] Test token refresh.
- [ ] Test TikTok request signatures.
- [ ] Test PH seller API permissions.
- [ ] Test PH creator API permissions.
- [ ] Test bestseller ranking endpoints.
- [ ] Test actual API response schemas.
- [ ] Test authorized reference video retrieval.
- [ ] Test affiliate product discovery.
- [ ] Test affiliate product identifier retrieval.
- [x] Test combined ranking calculations.
- [x] Test evidence validation.
- [x] Test blueprint generation.
- [ ] Test LLM structured outputs.
- [ ] Test image generation.
- [ ] Test video generation.
- [ ] Test optional English TTS.
- [x] Test slideshow generation.
- [x] Test FFmpeg rendering.
- [ ] Test QA rejection and recovery.
- [ ] Test publishing permission checks.
- [ ] Test one authorized video upload.
- [ ] Test correct product anchor attachment.
- [ ] Verify actual TikTok publication.
- [x] Test affiliate order reconciliation.
- [ ] Test commission calculation.
- [ ] Test automation restart recovery.
- [x] Test duplicate job prevention.
- [x] Test API rate-limit handling.
- [x] Test desktop responsiveness.
- [x] Test tablet responsiveness.
- [x] Test mobile responsiveness.
- [ ] Benchmark daily 20-video production capacity.

## 31. DEPLOYMENT

- [ ] Inspect existing self-hosted server.
- [ ] Verify OS and available compute resources.
- [ ] Verify GPU compatibility.
- [x] Verify FFmpeg installation.
- [ ] Verify existing AI inference endpoints.
- [x] Configure Docker Compose services.
- [ ] Deploy PostgreSQL.
- [ ] Deploy Redis.
- [ ] Deploy backend API.
- [ ] Deploy frontend dashboard.
- [ ] Deploy workflow orchestrator.
- [ ] Deploy Celery workers.
- [ ] Deploy Celery Beat scheduler.
- [ ] Deploy media storage.
- [ ] Deploy reverse proxy.
- [ ] Configure HTTPS.
- [ ] Configure firewall.
- [ ] Configure application authentication.
- [ ] Configure monitoring.
- [ ] Configure automated backups.
- [ ] Configure storage retention.
- [ ] Configure automatic service restart.
- [ ] Configure log rotation.
- [ ] Verify production health checks.
- [ ] Verify remote dashboard accessibility.

## 32. FIRST PRODUCTION RUN

- [x] Open AI-Tomatic Tok dashboard.
- [x] Navigate to Settings.
- [ ] Enter Sulit Live TV account information.
- [ ] Enter authorized TikTok application credentials.
- [ ] Complete seller OAuth where required.
- [ ] Complete creator OAuth.
- [ ] Test TikTok API capabilities.
- [ ] Configure self-hosted LLM endpoint.
- [ ] Configure self-hosted Vision AI endpoint.
- [ ] Configure image generation endpoint.
- [ ] Configure video generation endpoint.
- [ ] Configure optional English TTS.
- [ ] Test all provider connections.
- [ ] Click Start Autopilot.
- [ ] Retrieve actual TikTok market data.
- [ ] Generate combined commercial ranking.
- [ ] Analyze actual successful reference videos.
- [ ] Extract evidence-backed creative patterns.
- [ ] Select eligible affiliate product.
- [ ] Generate original storyline.
- [ ] Generate complete production blueprint.
- [ ] Validate research evidence.
- [ ] Produce first 10–15-second video.
- [ ] Render final MP4.
- [ ] Validate final output.
- [ ] Verify correct affiliate product attachment.
- [ ] Publish through authorized TikTok workflow.
- [ ] Verify published video on Sulit Live TV.
- [ ] Store published video identifier.
- [ ] Begin performance tracking.
- [ ] Scale production after successful end-to-end validation.

## 33. FINAL ACCEPTANCE CRITERIA

- [ ] Modern responsive TikTok-inspired interface.
- [ ] Reusable account-independent application.
- [ ] Configurable credential input fields.
- [ ] Working official TikTok API integration.
- [ ] Verified Philippine API capability report.
- [ ] Working combined market intelligence engine.
- [ ] Working viral content analysis.
- [ ] Working evidence-backed product selection.
- [ ] Working seven-agent orchestration.
- [ ] Working original storyline generation.
- [x] Working production blueprint generation.
- [ ] Working self-hosted video production.
- [ ] Working realistic slideshow production.
- [x] Working 10–15-second video generation.
- [ ] Demonstrated capacity for 20 unique videos daily.
- [ ] Working automated quality assurance.
- [ ] Working authorized affiliate video publishing.
- [ ] Working product anchor verification.
- [x] Working publishing queue and manual fallback.
- [ ] Working affiliate order tracking.
- [ ] Working commission reconciliation.
- [ ] Working continuous learning feedback loop.
- [ ] Working single-click Autopilot.
- [x] Persistent production and activity logs.
- [x] Zero paid advertising expenditure.
- [x] No hardcoded account credentials.
- [ ] No fabricated market metrics.
- [x] No unverified claims of guaranteed virality.
- [ ] No unsupported affiliate product demonstrations.
- [ ] No unconditional publishing beyond account permissions.

## 34. MASTER DEVELOPMENT DIRECTIVES

01. INTELLIGENCE BEFORE PRODUCT SELECTION.
02. EVIDENCE BEFORE STORYLINE FORMULATION.
03. BLUEPRINT VALIDATION BEFORE VIDEO GENERATION.
04. QUALITY ASSURANCE BEFORE PUBLISHING.
05. OFFICIAL TIKTOK APIS FIRST.
06. SELF-HOSTED AI INFRASTRUCTURE FIRST.
07. ENGLISH-ONLY CONTENT.
08. OPTIONAL VOICE-OVER.
09. REALISTIC AND ORIGINAL VISUAL CONTENT.
10. MAXIMUM 20 UNIQUE DAILY PRODUCTION JOBS.
11. ZERO PAID ADVERTISING.
12. NO RANDOM PRODUCT SELECTION.
13. NO RANDOM CREATIVE GENERATION.
14. NO FABRICATED PERFORMANCE METRICS.
15. NO UNNECESSARY GPU OR TOKEN CONSUMPTION.
16. EVERY PRODUCTION DECISION MUST BE AUDITABLE.
17. EVERY PUBLISHED VIDEO MUST FEED THE LEARNING ENGINE.
18. FOLLOW ACTUAL API PERMISSIONS AND PUBLISHING LIMITS.
19. OPTIMIZE FOR SETTLED COMMISSIONS, NOT JUST VIRAL VIEWS.
20. TIKTOK ONLY — NO MULTI-PLATFORM EXPANSION.

## 35. CURRENT IMPLEMENTATION BLOCKERS

- [ ] Obtain authorized TikTok application credentials.
- [ ] Validate Philippine-market bestseller API access.
- [ ] Validate authorized competitor video media availability.
- [ ] Validate affiliate product discovery permissions.
- [ ] Validate shoppable video publishing permissions.
- [ ] Validate account-specific publishing limits.
- [ ] Validate affiliate order and commission API access.
- [ ] Configure actual self-hosted inference endpoints.
- [ ] Benchmark actual GPU production capacity.

Do not block frontend, database, orchestration or local
production development while awaiting external API access.

Use clearly labeled fixtures for development testing.
Replace fixtures with verified live data before production.

## FINAL SYSTEM FLOW


```text
                 AI-TOMATIC TOK
                       |
               START AUTOPILOT
                       |
              TIKTOK NATIVE API
                       |
              MARKET INTELLIGENCE
                       |
              VIRAL INTELLIGENCE
                       |
               COMBINED RANKING
                       |
            COMMERCIAL TOPIC DISCOVERY
                       |
             AFFILIATE PRODUCT MATCH
                       |
                CREATIVE DIRECTOR
                       |
              PRODUCTION BLUEPRINT
                       |
               EVIDENCE VALIDATION
                       |
             SELF-HOSTED GENERATION
                       |
              FFMPEG POST-PROCESS
                       |
                QUALITY ASSURANCE
                       |
                PUBLISHING QUEUE
                       |
              AUTHORIZED TIKTOK POST
                       |
                AFFILIATE PRODUCT
                       |
                 CUSTOMER ORDERS
                       |
               AFFILIATE COMMISSION
                       |
              PERFORMANCE ANALYTICS
                       |
               CONTINUOUS LEARNING
                       |
                 REPEAT THE CYCLE
```
