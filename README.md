# AI Creative Director

**Turn any website or product into a polished 60-second vertical video ad — with zero editing skills.**

AI Creative Director is an end-to-end video ad creation pipeline. You provide a website URL and a creative brief, the AI plans a professional storyboard, tells you exactly what screenshots to upload for each scene, then generates voiceover narration and stitches everything into a ready-to-post TikTok/Reels/Shorts ad.

---

## How It Works

### Two-Phase Pipeline

**Phase 1 — AI Plans the Narrative**

1. User provides a website URL (or raw video) + a creative brief (product name, description, CTA, key stats, target audience, brand colors)
2. The system scrapes the website content using Bright Data
3. Claude Sonnet 4 analyzes the content and generates a complete storyboard:
   - 14-22 fast-paced scenes (2-4 seconds each) with bold caption text
   - Scene-by-scene asset descriptions telling the user exactly what screenshots to upload
   - 3-5 narration segments — continuous voiceover blocks placed strategically (not wall-to-wall — 30-40% of the video is intentionally silent for rhythm)
   - Auto-selects the best template from 5 options (Product Showcase, Problem-Solution, Feature Reel, Social Proof, Before/After)
4. Pipeline pauses and presents the storyboard to the user

**Phase 2 — User Provides Assets, AI Renders**

1. User uploads images mapped to specific scenes (each scene tells them exactly what to upload)
2. TTS voiceover is generated for each narration segment (3-5 API calls, not 20+)
3. The stitcher assembles the final video:
   - User screenshots are animated with a Ken Burns zoom effect
   - Title cards are rendered with PIL (product name, CTA, stats, brand logo)
   - Bold text captions are composited on every scene (5 styles: bottom-third, full-center, title card, side callout, stat-big)
   - Narration audio is placed as a timeline layer at specific timestamps
4. Final 9:16 vertical MP4 is uploaded and ready to download

### Smart Audio Design

Instead of generating one audio clip per scene (which caused API timeouts and unnatural pacing), the system generates **3-5 narration segments** that flow naturally over groups of visual scenes. Silent sections with caption-only scenes create the rhythm that makes professional ads feel engaging.

---

## Tech Stack

### Backend (Python)

| Technology                         | Purpose                                                                                      |
| ---------------------------------- | -------------------------------------------------------------------------------------------- |
| **FastAPI**                        | REST API + WebSocket for real-time progress updates                                          |
| **MoviePy 2.2**                    | Video stitching, clip concatenation, audio compositing                                       |
| **Pillow (PIL)**                   | Caption rendering — text overlays rendered as 2x resolution PNGs for crisp anti-aliased text |
| **Claude Sonnet 4** (via InsForge) | AI storyboard generation — creative direction, scene planning, narration writing             |
| **WaveSpeed Qwen3 TTS**            | Text-to-speech voiceover generation                                                          |
| **WaveSpeed Whisper**              | Video transcription (for raw video input)                                                    |
| **InsForge**                       | Database (projects, storyboards, assets), file storage (S3-compatible), AI chat proxy        |
| **Tinyfish AI**                    | Website scraping — converts any URL to structured markdown                                   |

### Frontend (TypeScript)

| Technology              | Purpose                             |
| ----------------------- | ----------------------------------- |
| **Next.js 16**          | React framework with App Router     |
| **React 19**            | UI components                       |
| **Tailwind CSS v4**     | Styling with dark theme             |
| **WebSocket + Polling** | Real-time pipeline progress updates |

### Infrastructure

| Service      | Purpose                                   |
| ------------ | ----------------------------------------- |
| **Zeabur**   | Deployment (frontend + backend)           |
| **InsForge** | Backend-as-a-service (database + storage) |

---

## Project Structure

```
agent_forge_hackathon/
  backend/
    api/
      routes.py          # REST endpoints + WebSocket
      websocket.py       # Real-time progress broadcasting
    clients/
      insforge_client.py # Database, storage, AI chat
      wavespeed_client.py # TTS, transcription
      brightdata_client.py # Web scraping
    services/
      pipeline.py        # Two-phase orchestration
      storyboard.py      # AI storyboard generation (Claude)
      stitcher.py        # Video assembly (MoviePy)
      captions.py        # PIL-based text overlay rendering
      templates.py       # 5 video template definitions
      tts.py             # Voiceover generation
    models/
      schemas.py         # Pydantic data models
    assets/
      fonts/             # Inter Bold + Regular (bundled)
  frontend/
    app/
      page.tsx           # 3-step creative brief wizard
      project/[id]/
        page.tsx         # Studio page (progress + asset upload)
        download/page.tsx # Video preview + download
    components/
      StoryboardViewer.tsx # Scene list with upload slots
      CreativeBriefForm.tsx # Product info form
      AssetUploader.tsx    # Screenshot + logo upload
      ProgressTimeline.tsx # 6-stage progress indicator
      Dropzone.tsx         # File upload component
    lib/
      api.ts             # API client functions
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- API keys for: InsForge, WaveSpeed, Bright Data

### Setup

```bash
# Clone
git clone <repo-url>
cd agent_forge_hackathon

# Backend
cd backend
python -m venv env
source env/bin/activate
pip install -r requirements.txt
cp ../.env.example .env  # Fill in your API keys
uvicorn main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

### Environment Variables

```
WAVESPEED_API_KEY=       # WaveSpeed API key (TTS + transcription)
INSFORGE_BASE_URL=       # InsForge app URL
INSFORGE_API_KEY=        # InsForge API key
INSFORGE_BUCKET_NAME=    # Storage bucket name
BRIGHTDATA_API_KEY=      # Bright Data API key
BRIGHTDATA_ZONE=         # Bright Data scraping zone
NEXT_PUBLIC_BACKEND_URL= # Backend URL for frontend
```

---

## Key Design Decisions

1. **Asset-first approach** — No AI video generation (Luma, Runway, etc). User-provided screenshots with Ken Burns animation look more authentic and professional than AI-generated video.

2. **Decoupled narration** — Audio segments are separate from visual scenes. This enables natural pacing where some scenes are silent (caption-only) and voiceover flows across multiple visual cuts.

3. **Two-phase pipeline** — AI plans first, then the user provides exactly what's needed. This eliminates wasted generation and gives users creative control.

4. **PIL for captions, not ImageMagick** — MoviePy's TextClip requires ImageMagick. Rendering captions as PNG images with Pillow is more portable and renders at 2x resolution for crisp text.

5. **5 template system** — The AI auto-selects the best narrative structure based on content analysis, but all follow proven ad creative patterns (hook, problem-solution, feature reel, social proof, before/after).
