# LiveFit AI

LiveFit AI is a live gym companion that counts reps, observes exercise form, and gives spoken coaching cues.

## What works in this MVP

- Start a live workout from the Dashboard; the coach briefly introduces the exercise, then gives spoken form cues when movement needs attention.
- See a live movement outline, rep count, and simple movement cues.
- Choose bodyweight squats, bicep curls, overhead triceps extensions, shoulder presses, or lateral raises.
- Ask the live coach a typed or spoken question; the Groq-powered answer is optional.
- Review and remove past workouts.
- Create an account to keep workouts private, or choose **Try demo** for an eight-hour guest session.
- Browse the REST API at `/docs`.

Recorded-video upload and review are paused in the Streamlit UI. The corresponding REST API endpoints remain available for future work.

The landing-page workout photo is a public-domain U.S. Marine Corps photo by Cpl. Courtney C. White, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:First_Lt._Jennifer_Silvers_does_bicep_curls_at_Air_Station_Fitness_Center_USMC-110816-F-2786W-001.jpg).

The live camera is sampled continuously (one small image at a time) and sent to the configured LiveFit service for analysis. Images are not saved. Rep and form checks are exercise-specific visual estimates; they are not medical assessments and cannot verify every aspect of form.

## Requirements

- Windows 10/11 with Python 3.12 or 3.13
- A webcam for live camera testing
- Optional Groq API key for the text coach

MediaPipe 0.10.35 is included for Python 3.12/3.13. The app uses its Pose Landmarker Tasks API (not the removed legacy `mp.solutions.pose` API). On first pose initialization, it downloads the official Lite model to the ignored `data/models/` folder. This requires an internet connection once. If initialization fails, the API reports tracking as unavailable rather than producing a confident assessment.

## Set up on Windows

Open PowerShell in this project folder:

```powershell
cd "C:\Users\Adithya\OneDrive\Desktop\livefit-ai"
```

Create and activate a virtual environment:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use the venv interpreter directly in the commands below, or allow scripts for this terminal with:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Create `.env` only if you do not already have one. This avoids overwriting existing local credentials:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

Set the optional text-coach values in `.env`:

```dotenv
GROQ_API_KEY=your_rotated_groq_key
GROQ_MODEL=llama-3.3-70b-versatile
```

Do not include quotes around values unless the value itself requires them. Never share `.env` or commit it.

## Start the application

From the project folder, activate the virtual environment and start both services with one command:

```powershell
.\.venv\Scripts\Activate.ps1
python scripts\start.py
```

Open these addresses:

- App: <http://localhost:8501>
- API docs: <http://localhost:8000/docs>
- Health check: <http://localhost:8000/health>

The app opens on the LiveFit AI Home page. **Sign up** or **log in** to save workouts to your account, or choose **Try demo** to start immediately without registering. The Dashboard starts live workouts, opens coach chat, and shows your session history. Camera access is requested only when you start a live workout. The navigation bar has an animated light/dark theme switch.

The launcher waits for FastAPI's health check before opening Streamlit. Press `Ctrl+C` once in the launcher terminal to stop both services.

## Use the features

### Live Coaching

1. Open **Dashboard** and select **Start live workout**. The coach gives a brief exercise introduction before the set begins.
2. Choose an exercise and allow camera access.
3. Follow the on-screen camera-positioning tip for that exercise.
4. Move at a comfortable pace. The coach follows along, counts reps, and speaks when it detects a form concern. The voice uses the best available English voice from your browser; available voices vary by device.
5. Select **Finish workout** when you are done.

For bicep curls, keep your upper arm still and move only your forearm. A curl with noticeable upper-arm movement is not counted, and the coach will cue you to correct your form.

The browser sends small camera images only to the configured LiveFit service; raw workout images are not sent to Groq. Optional spoken questions use your browser's speech-recognition service.

### Coach questions

During a live workout, ask a question by typing or using the microphone button. Afterward, choose a workout under **Ask your coach** on the Dashboard. Groq receives a compact workout summary, recent chat history, and your question—not raw video. If Groq is not configured or unavailable, the app provides a local answer using recorded findings or general exercise cues; it does not claim that form was assessed when tracking was insufficient.

### Live coach avatar

The live workout screen includes an animated coach alongside your camera preview. It speaks immediate movement cues using your browser's voice. Voice questions are optional; typing remains available if your browser does not support speech input.

## Check configuration and run tests

Run tests from the project directory:

```powershell
python -m pytest -q
```

## API endpoints

The video upload and analysis endpoints are API-only while the Streamlit workflow is paused.

- `POST /api/v1/sessions`
- `POST /api/v1/auth/signup`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/demo`
- `POST /api/v1/auth/logout`
- `POST /api/v1/sessions/{id}/video`
- `POST /api/v1/sessions/{id}/analyze`
- `POST /api/v1/sessions/{id}/start`
- `POST /api/v1/sessions/{id}/frame`
- `POST /api/v1/sessions/{id}/events`
- `POST /api/v1/sessions/{id}/finish`
- `GET /api/v1/sessions/{id}`
- `GET /api/v1/sessions/{id}/analysis`
- `POST /api/v1/sessions/{id}/chat`
- `GET /api/v1/sessions/{id}/chat`
- `POST /api/v1/sessions/{id}/avatar`
- `GET /api/v1/avatar/status`
- `DELETE /api/v1/sessions/{id}`
- `GET /health`

## Local data and privacy

- SQLite database: `livefit.db`
- Uploaded videos: `data/videos/`
- Session deletion removes associated chat, analysis, avatar records, and the session's local uploaded video.
- `.env`, the database, and video uploads are excluded from Git.
- Movement observations are approximate 2D heuristics; they do not diagnose injury or guarantee safety.
- Workout APIs require a bearer token. Registered accounts keep their sessions separate; demo tokens expire after eight hours. Use HTTPS and add rate limiting before exposing the service publicly.

## Docker

```powershell
docker build -t livefit-ai .
docker run --rm -p 8000:8000 livefit-ai
```

The Dockerfile starts the API. Run Streamlit separately for the UI.
