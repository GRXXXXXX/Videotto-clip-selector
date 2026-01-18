Videotto Clip Selector

AI-powered video clip extraction system that automatically identifies the top 3 most engaging segments from any video.


FEATURES

- Smart Clip Detection: Multi-dimensional analysis using audio, content, and visual metrics
- Real-time Progress Tracking: Monitor processing status as it happens
- Modern Web UI: Beautiful dark-themed interface with smooth animations
- RESTful API: Clean API endpoints for integration


ARCHITECTURE

┌─────────────────┐     ┌──────────────────────┐
│   React UI      │────▶│   FastAPI Backend    │
│   (Vite)        │◀────│                      │
└─────────────────┘     │  ┌────────────────┐  │
                        │  │ Clip Analyzer  │  │
                        │  │  - Audio RMS   │  │
                        │  │  - Whisper     │  │
                        │  │  - Frame Diff  │  │
                        │  └────────────────┘  │
                        └──────────────────────┘


HOW CLIP RANKING WORKS

The system uses a weighted multi-dimensional scoring model:

Dimension        | Weight | Method
-----------------|--------|------------------------------------------
Audio Energy     | 40%    | RMS analysis via librosa
Content          | 30%    | Speech transcription (Whisper) + keyword detection
Visual           | 30%    | Frame difference analysis for scene dynamics

Final Score = 0.4 x Audio + 0.3 x Content + 0.3 x Visual

Why These Metrics?

1. Audio Energy: Exciting moments typically have higher audio levels (laughter, emphasis, music)
2. Content Analysis: Important keywords ("key", "summary", "amazing") indicate valuable segments
3. Visual Dynamics: Moderate scene changes suggest engaging content (not too static, not too chaotic)


QUICK START

Prerequisites:
- Python 3.9+
- Node.js 18+
- FFmpeg (for video processing)

Installation:

Clone the repository
  git clone <your-repo-url>
  cd videotto-clip-selector

Backend setup
  cd backend
  python -m venv venv
  source venv/bin/activate  (Windows: venv\Scripts\activate)
  pip install -r requirements.txt

Frontend setup
  cd ../frontend
  npm install


Running the Application

Terminal 1 - Backend:
  cd backend
  source venv/bin/activate
  python main.py
  (API running at http://localhost:8000)

Terminal 2 - Frontend:
  cd frontend
  npm run dev
  (UI running at http://localhost:3000)

Open http://localhost:3000 in your browser.


API ENDPOINTS

Method | Endpoint             | Description
-------|----------------------|-----------------------
POST   | /api/upload          | Upload video for analysis
GET    | /api/status/{task_id}| Get processing status
GET    | /api/results/{task_id}| Get analysis results

Example Response:

{
  "task_id": "abc123",
  "status": "completed",
  "clips": [
    {
      "rank": 1,
      "start_time": "02:30",
      "end_time": "03:00",
      "score": 85.5,
      "explanation": "High audio energy indicating exciting content; Contains 2 important keyword(s)"
    }
  ]
}


TECHNOLOGY STACK

Layer            | Technology
-----------------|--------------------------------------------
Frontend         | React 18, Vite, CSS
Backend          | FastAPI, Python 3.9+
Video Processing | MoviePy, FFmpeg
Audio Analysis   | librosa
Speech-to-Text   | OpenAI Whisper


PROJECT STRUCTURE

videotto-clip-selector/
├── backend/
│   ├── main.py              (FastAPI application)
│   ├── clip_analyzer.py     (Scoring algorithm)
│   ├── requirements.txt
│   └── uploads/
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── components/
│   │       ├── VideoUpload.jsx
│   │       ├── ProgressTracker.jsx
│   │       └── ResultsDisplay.jsx
│   ├── package.json
│   └── vite.config.js
└── README.md


TRADEOFFS AND DECISIONS

Fixed 30-Second Clips
- Pros: Consistent clip length, simplified algorithm
- Cons: May miss shorter highlights
- Alternative: Dynamic boundary detection using audio silence

Polling vs WebSocket
- Chose: HTTP polling (every 2 seconds)
- Why: Simpler implementation, sufficient for this use case
- Future: WebSocket for real-time updates

Whisper Base Model
- Chose: base model (74M parameters)
- Why: Balance between speed and accuracy
- Future: Allow model selection based on needs


FUTURE IMPROVEMENTS

With more time, I would add:

1. WebSocket Real-time Updates - Smoother progress tracking
2. GPU Acceleration - CUDA support for faster Whisper inference
3. Dynamic Clip Length - Detect natural content boundaries
4. YouTube/URL Input - Download and process from URLs
5. Clip Export - Generate actual MP4 files for each clip
6. Face Detection - Prioritize clips with faces/speakers
7. Sentiment Analysis - Detect emotional peaks


AUTHOR

Built for Videotto Engineering Internship Exercise

---

This project demonstrates video processing, AI-assisted analysis, full-stack development, and modern UI design.
