# ClipForge 🎬

**AI-powered vertical clip generator.** Turn long-form videos into short, captioned, music-backed vertical clips automatically.

---

## Quick Start (one command)

```bash
# 1. Clone
git clone <repo-url> clipforge
cd clipforge

# 2. Copy env
cp .env.example .env
# Open .env and add your GEMINI_API_KEY (or ANTHROPIC_API_KEY)

# 3. Seed placeholder music & SFX (requires FFmpeg on PATH)
python assets/seed_assets.py

# 4. Start everything
docker compose up --build
```

Open http://localhost:3000 and http://localhost:8000/health

> **Windows note:** Docker Desktop with WSL2 backend is recommended.
> If you see CRLF issues run `git config --global core.autocrlf false` before cloning.
> On Windows you can also run `python` instead of `python3`.

---

## Architecture

```
web/      ->  Next.js 15 frontend (TypeScript, Tailwind, shadcn/ui, Framer Motion)
api/      ->  FastAPI backend (Python 3.11)
worker/   ->  RQ pipeline workers (download -> transcribe -> select -> render)
assets/   ->  Music & SFX library with manifest.json
data/     ->  Local SQLite DB + uploaded/rendered files (git-ignored)
tests/    ->  pytest unit tests
```

## Services (docker compose up)

| Service | Port | Description |
|---|---|---|
| `web` | 3000 | Next.js frontend |
| `api` | 8000 | FastAPI backend |
| `worker` | - | RQ worker (no port) |
| `redis` | 6379 | Queue + pub/sub |
| `db` | 5432 | Postgres (profile: `--profile postgres`) |

---

## Configuration

All config lives in `.env` (see `.env.example`). Key variables:

| Variable | Default | Description |
|---|---|---|
| `LLM_PROVIDER` | `gemini` | `gemini` or `claude` |
| `GEMINI_API_KEY` | _(empty)_ | Required for Gemini LLM |
| `ANTHROPIC_API_KEY` | _(empty)_ | Required for Claude LLM |
| `WHISPER_MODEL_SIZE` | `small` | `tiny` / `base` / `small` / `medium` / `large-v3` |
| `WHISPER_DEVICE` | `cpu` | `cpu` or `cuda` |
| `MAX_UPLOAD_SIZE_MB` | `500` | Max upload file size |
| `MAX_VIDEO_DURATION_SECONDS` | `3600` | 1 hour max |
| `DEFAULT_USER_CREDITS` | `10` | Credits per new user |
| `STORAGE_BACKEND` | `local` | `local` or `s3` |

---

## Running Tests

```bash
# Install test deps (once)
pip install fastapi pydantic pydantic-settings sqlalchemy python-dotenv pytest

# Run tests
pytest tests/ -v
```

Expected output: **15 tests passing** (scoring formula, boundary snapping, overlap removal, ASS helpers).

---

## Music & SFX Library

ClipForge ships with **FFmpeg-synthesized placeholder tracks** so the pipeline works out of the box.

### Adding real royalty-free tracks

1. Download from one of these sources:
   - [Pixabay Music](https://pixabay.com/music/) -- CC0, free commercial use
   - [Mixkit](https://mixkit.co/free-stock-music/) -- Free for most use cases
   - [Freesound](https://freesound.org/) -- Filter by CC0 license
   - [Epidemic Sound](https://www.epidemicsound.com/) -- Subscription, broad licensing

2. Drop `.mp3` / `.wav` files into `assets/music/` or `assets/sfx/`.

3. Edit `assets/music/manifest.json`:
   ```json
   {
     "tracks": [
       {
         "id": "my_track_01",
         "file": "my_track_01.mp3",
         "mood_tags": ["energetic", "motivational"],
         "bpm": 128,
         "license": "CC0",
         "source_url": "https://pixabay.com/music/..."
       }
     ]
   }
   ```

4. Click **Refresh Library** in the app (Admin > Assets) or `POST /admin/assets/refresh`.

> **Important:** Never add tracks you do not have explicit rights to use.

---

## YouTube Terms of Service Notice

Downloading YouTube videos with yt-dlp may violate
[YouTube's Terms of Service](https://www.youtube.com/t/terms) (Section 5.B).
ClipForge provides this capability solely for users who **own the content** or have
**explicit written permission** from the rights holder to repurpose it.
The rights acknowledgement checkbox on every project creation is a hard requirement.
ClipForge developers are not responsible for misuse.

---

## Production Deployment

_(Full guide in Phase 4 -- `docs/deployment.md`)_

**Quick overview:**
- **Frontend:** Vercel (`vercel deploy` from `web/`)
- **API:** Railway or Fly.io (use `api/Dockerfile`)
- **Worker:** Modal.com or RunPod (GPU optional for faster transcription)
- **Storage:** Cloudflare R2 (`STORAGE_BACKEND=s3` + R2 credentials)
- **DB:** Railway Postgres or Supabase

---

## Phase Status

| Phase | Status | Description |
|---|---|---|
| 0 | ✅ Done | Repo scaffold, Docker Compose, health checks, DB, seed assets |
| 1 | ✅ Done | Ingest, transcribe, Gemini clip picking, 9:16 reframe, ASS captions, export; full UI |
| 2 | 🔜 Next | Mood-matched music + ducking, SFX, caption presets, per-clip music controls |
| 3 | ⬜ Planned | Full UI, clip editor, auth, credits system |
| 4 | ⬜ Planned | Production hardening, S3/R2, deploy guide, full test suite |

---

## Known Limitations (Phase 1)

- **First run is slow:** Docker build ~5–10 min (large ML deps). Whisper `small` model downloads ~460 MB on first use inside the worker container.
- **No real auth yet:** All requests use a single dev user. Auth arrives in Phase 3.
- **MediaPipe face tracking** is optional — if it fails to load, falls back to center crop (graceful).
- **librosa audio analysis** is optional — if it fails to load, only LLM scores are used for clip selection.
- **PySceneDetect** is optional — if it fails, scene change signals are skipped.
- **Music/SFX are placeholder** FFmpeg-synthesized tones — real audio mixing arrives in Phase 2.
- **SQLite + single worker** only: use Postgres + multiple worker replicas for production concurrency.
- **No file cleanup:** Old uploads/clips are not auto-deleted (Phase 4).
- **YouTube downloads** may fail for age-restricted, region-locked, or DRM-protected content.
