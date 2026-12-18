# LiveFit AI — Live Fitness Coach & Form Analyzer

**Document:** `PRD.md`  
**Version:** 2.0  
**Status:** Finalised product scope  
**Product type:** Python-based AI fitness coaching and exercise-form analysis platform  
**Primary modes:** Live camera coaching and recorded-video analysis

---

## 1. Executive Summary

**LiveFit AI** is a Python-based fitness coaching application that analyses exercise technique through two equally important workflows:

1. **Live Coaching:** The user exercises in front of a webcam or supported camera. The application tracks body pose, evaluates movement, counts repetitions, and provides timely feedback while the exercise is happening.
2. **Recorded Video Analysis:** The user uploads a previously recorded workout video. The application analyses the session and returns a structured report with repetition counts, movement observations, confidence indicators, and coaching suggestions.

The system combines computer vision and deterministic movement analysis with a conversational LLM coach powered by **Groq**. An optional **Beyond Presence** avatar presents coach responses in a more engaging virtual-coach experience, subject to the provider's verified API capabilities.

The product must distinguish measured computer-vision observations from LLM-generated explanations. The LLM explains and contextualises results; it does not invent measurements, diagnose injuries, or replace the movement-analysis engine.

### Product vision

A practical AI fitness coach that can observe exercises live or review recorded workouts, explain technique feedback, and help users improve their movement consistency.

### Product principles

1. **Two first-class modes:** live coaching and recorded analysis are both core product workflows.
2. **Evidence before explanation:** feedback must be grounded in pose data, movement features, and validated rules.
3. **Low-latency live feedback:** immediate cues must not depend on a network LLM call for every frame.
4. **Safety and honesty:** show uncertainty, avoid medical claims, and abstain when video evidence is insufficient.
5. **Modular engineering:** video capture, pose analysis, LLM, API, and avatar integrations remain independently testable.
6. **Graceful degradation:** core analysis and text feedback must continue if Groq or Beyond Presence is unavailable.

---

## 2. Goals and Success Criteria

### 2.1 Product goals

- Support live camera-based exercise coaching.
- Support recorded-video upload and post-workout analysis.
- Extract body landmarks and calculate exercise-specific movement features.
- Count repetitions and identify supported technique indicators.
- Give timely visual and audio feedback during live exercise.
- Generate clear session summaries and coaching explanations using Groq.
- Provide a session-aware chatbot for follow-up questions.
- Offer an optional Beyond Presence avatar experience.
- Expose core capabilities through a documented REST API.
- Save session history and compare compatible sessions over time.

### 2.2 MVP success criteria

A test user must be able to:

1. Open Live Coaching and start a camera session.
2. See pose landmarks or a clear tracking status.
3. Perform a supported exercise and receive repetition counts and supported feedback.
4. Stop the session and view a summary.
5. Upload a recorded clip and receive a comparable analysis report.
6. Ask the AI coach questions grounded in the analysis.
7. Access core session and analysis operations through documented API endpoints.
8. Continue using core text and analysis features if an external AI/avatar provider fails.

### 2.3 Non-goals

- Medical diagnosis, rehabilitation, injury detection, or treatment.
- Guarantees that an exercise is safe or that injuries will be prevented.
- Accurate analysis of every exercise, camera angle, body type, or gym environment.
- Automated recognition of weights or resistance loads.
- A custom foundation model.
- Fully autonomous training plans.
- Social feeds, leaderboards, subscriptions, or gym-management tools.

---

## 3. Target Users and User Stories

### Primary user

A recreational gym-goer who wants accessible technique feedback while exercising and the ability to review recorded sets afterwards.

### Core user stories

| ID | User story | Priority |
|---|---|---|
| US-01 | As a user, I can start a live camera session for a supported exercise. | P0 |
| US-02 | As a user, I can see whether my body is being tracked reliably. | P0 |
| US-03 | As a user, I can see live rep counts and receive supported form cues. | P0 |
| US-04 | As a user, I can end a live session and review its summary. | P0 |
| US-05 | As a user, I can upload a recorded exercise video for analysis. | P0 |
| US-06 | As a user, I can view observations, evidence, confidence, and limitations. | P0 |
| US-07 | As a user, I can ask questions through a session-aware AI chatbot. | P0 |
| US-08 | As a user, I can hear or see coach responses through an optional avatar experience. | P1 |
| US-09 | As a user, I can compare previous sessions where measurements are comparable. | P1 |
| US-10 | As a developer, I can use the REST API to create sessions and retrieve results. | P0 |
| US-11 | As a user, I can delete my videos and session data. | P0 |

---

## 4. Product Modes and Scope

Both modes are core product capabilities. The implementation may deliver them in stages, but the architecture and API must account for both from the beginning.

### 4.1 Live Coaching Mode

The user grants camera access, selects an exercise, follows camera-position guidance, and starts a live session.

The application:

1. Captures frames from the user's camera.
2. Processes frames locally using Python and a pose-estimation component.
3. Tracks body landmarks and their confidence/visibility.
4. Calculates movement features and identifies exercise phases.
5. Counts repetitions using exercise-specific logic.
6. Applies validated technique checks.
7. Displays immediate cues, rep count, and tracking status.
8. Uses audio feedback for concise cues where enabled.
9. Sends meaningful events or session summaries to the Groq-powered coach for conversational explanation.
10. Saves the session summary when the user finishes.

**Live latency design:** frame capture, pose estimation, rep counting, and simple rule-based cues should run locally. Do not call Groq for every frame or every small landmark change. Use the LLM for event-driven explanations, questions, and summaries.

### 4.2 Recorded Video Analysis Mode

The user uploads a supported clip.

The application:

1. Validates file type, size, duration, and video readability.
2. Checks whether the person and required landmarks are sufficiently visible.
3. Extracts pose landmarks across sampled or processed frames.
4. Calculates movement features and repetition segments.
5. Applies exercise-specific checks.
6. Produces a structured report with observations, evidence, confidence, and limitations.
7. Makes the report available to the chatbot.

### 4.3 Release plan

**Phase 1 — Core analysis foundation**
- Python application and FastAPI.
- Video validation and ingestion.
- Pose estimation and movement-feature pipeline.
- One supported exercise: bodyweight squat.
- Rep counter and explainable form checks.
- Shared analysis-result schema used by both modes.

**Phase 2 — Both user workflows**
- Live webcam capture and live pose tracking.
- Live rep counting and immediate visual cues.
- Recorded-video upload and full report.
- Session summary and persistence.
- Basic web UI.

**Phase 3 — Conversational coach and avatar**
- Groq-powered chatbot.
- Session-grounded explanations and summaries.
- Beyond Presence integration after API capability verification.
- Optional speech/avatar presentation.

**Phase 4 — Expansion and hardening**
- Add exercises such as push-ups and biceps curls only after validation.
- Session comparisons.
- Authentication, production storage, monitoring, deployment, and stronger evaluation.
- Improve live performance and recovery from camera/provider interruptions.

---

## 5. Functional Requirements

### 5.1 User and session management

- **FR-001:** Create a session with a unique ID, mode (`live` or `recorded`), exercise, timestamps, and status.
- **FR-002:** Support session retrieval and deletion.
- **FR-003:** Track states such as `created`, `ready`, `recording`, `queued`, `processing`, `completed`, `failed`, and `cancelled` as appropriate to the mode.
- **FR-004:** Scope all session data and chat history to the authorised user.
- **FR-005:** The local MVP may use anonymous sessions; authentication is required before exposing private user data publicly.

### 5.2 Camera and live-session management

- **FR-010:** The UI shall request camera permission and clearly explain why it is needed.
- **FR-011:** The user shall be able to start, pause, resume, and end a live session.
- **FR-012:** The system shall show camera status, pose-tracking status, and whether required landmarks are visible.
- **FR-013:** The system shall guide the user on camera placement, lighting, framing, and the recommended view for the selected exercise.
- **FR-014:** The system shall handle camera permission denial, camera disconnection, unavailable devices, and processing errors.
- **FR-015:** The system shall not display confident form feedback when tracking quality is below the configured threshold.
- **FR-016:** The application shall make it clear when camera frames are processed locally and what data, if any, is sent to external services.

### 5.3 Recorded-video ingestion

- **FR-020:** Accept supported video uploads through the UI and API.
- **FR-021:** Validate file type, size, duration, and decodability before processing.
- **FR-022:** Reject or flag unsupported formats, corrupted clips, insufficient visibility, severe occlusion, and multiple-person footage where the analysis cannot reliably isolate one person.
- **FR-023:** Report progress and processing status for longer videos.
- **FR-024:** Provide clear camera/framing guidance for future recordings.

**Initial configurable local-MVP limits:**
- Maximum upload size: 100 MB.
- Maximum clip duration: 90 seconds.
- Accepted formats: MP4 and MOV where supported by the installed decoder.
- One primary person per clip.

These limits are implementation defaults, not permanent product constraints.

### 5.4 Pose estimation and movement analysis

- **FR-030:** Extract body landmarks and per-landmark visibility/confidence values.
- **FR-031:** Timestamp landmark observations for temporal analysis.
- **FR-032:** Smooth noisy landmark sequences where appropriate.
- **FR-033:** Derive exercise-specific features, such as joint angles, relative body positions, range of motion proxies, and movement phases.
- **FR-034:** Identify repetitions using a documented state machine or validated temporal method.
- **FR-035:** Apply form checks only when the required landmarks and camera view are adequate.
- **FR-036:** Attach evidence, confidence, and limitations to every form observation.
- **FR-037:** Share a common analysis interface between live and recorded modes, while allowing different processing strategies.

#### Initial exercise: bodyweight squat

Candidate measurements and observations:

- Repetition count and movement phases.
- Estimated squat depth using hip, knee, and ankle geometry.
- Knee-tracking proxy, only when the view supports it.
- Trunk-inclination proxy.
- Left/right asymmetry indicators, only when the view supports comparison.
- Tempo and time spent in movement phases.

These are screening heuristics, not universal biomechanical standards. Thresholds must be configurable and validated using labelled sample videos. A deviation from one idealised movement template must not automatically be labelled unsafe or incorrect.

### 5.5 Live feedback

- **FR-040:** Display live rep count and current tracking state.
- **FR-041:** Display concise visual cues when a validated rule is triggered.
- **FR-042:** Avoid repeating the same cue on every frame; use event debouncing and cooldowns.
- **FR-043:** Support optional text-to-speech or audio cues for short, high-priority feedback.
- **FR-044:** Keep immediate feedback independent of Groq availability.
- **FR-045:** Allow the user to mute audio feedback.
- **FR-046:** Avoid distracting or excessive feedback during movement.
- **FR-047:** Show an uncertainty state instead of a technique judgement when tracking is poor.

Examples of possible cues, only when supported by the view and validated rules:
- “Try a little more depth.”
- “Move back into the camera frame.”
- “Tracking lost — adjust your position.”
- “Rep counted.”

### 5.6 Analysis results and session summaries

- **FR-050:** Produce a shared structured result for both live and recorded modes.
- **FR-051:** Include session ID, mode, exercise, rep count, observations, metrics, confidence, video/tracking quality, limitations, and analysis version.
- **FR-052:** Include per-repetition observations when reliable.
- **FR-053:** Provide an end-of-session summary for live mode.
- **FR-054:** Provide a full report for recorded mode.
- **FR-055:** Show “unable to assess” when evidence is insufficient.
- **FR-056:** Any overall score must be optional, explainable, and secondary to underlying observations. Avoid false precision.

### 5.7 Groq-powered LLM coach

- **FR-060:** Use Groq-hosted LLM inference through a provider abstraction.
- **FR-061:** Store API keys in environment variables or a secrets manager; never expose them to the browser or commit them.
- **FR-062:** Send the LLM a compact, validated session summary and relevant approved coaching context, not a continuous stream of raw video frames.
- **FR-063:** Explain observations in concise, beginner-friendly language.
- **FR-064:** Answer questions about the current session using its structured analysis.
- **FR-065:** Never invent rep counts, angles, measurements, errors, or user history.
- **FR-066:** State when the analysis lacks enough evidence.
- **FR-067:** Do not diagnose injuries, prescribe treatment, or guarantee safety.
- **FR-068:** Handle rate limits, timeouts, provider outages, malformed responses, and model changes.
- **FR-069:** Keep the model name configurable and verify current Groq model availability and account limits during implementation.

The free availability, model catalogue, rate limits, context limits, and terms of Groq may change. Do not design the product around a promise of unlimited free inference.

### 5.8 Chatbot

- **FR-070:** Provide a chat interface associated with a workout session.
- **FR-071:** Support questions such as:
  - “Why did you flag my squat depth?”
  - “What should I focus on in my next set?”
  - “Explain my knee-tracking observation.”
  - “How did this session compare with my previous one?”
  - “What does this measurement mean?”
- **FR-072:** Load only the authorised session context relevant to the question.
- **FR-073:** Keep conversation history isolated between users and sessions.
- **FR-074:** Distinguish measured session facts from general fitness education.
- **FR-075:** Do not recommend pushing through pain or increasing load based only on video analysis.
- **FR-076:** For pain or injury questions, avoid diagnosis and encourage appropriate professional assessment, particularly for persistent or concerning symptoms.

**Chat flow:**
1. Receive user message and session ID.
2. Verify session access.
3. Load structured analysis and relevant chat history.
4. Retrieve approved coaching guidance if needed.
5. Construct a constrained prompt.
6. Call Groq.
7. Validate the response and return it with the relevant observation references where possible.

### 5.9 Beyond Presence avatar

- **FR-080:** Support an optional Beyond Presence avatar as a presentation layer for coach responses.
- **FR-081:** Isolate the integration behind an `AvatarProvider` interface.
- **FR-082:** Send only approved coach text or supported audio/speech payloads.
- **FR-083:** Handle provider session creation, state, errors, and expiry according to current documentation.
- **FR-084:** Keep text coaching available when avatar generation or streaming fails.
- **FR-085:** Clearly identify the avatar as a virtual AI coach.

**Integration dependency:** Verify Beyond Presence's current API/SDK, developer access, authentication, supported input/output modes, streaming capability, latency, limits, pricing, and terms before committing to a specific interaction design. Do not assume it supports real-time interactive speech. If it supports generated avatar clips but not live streaming, use it for generated coach responses and keep immediate live cues local.

### 5.10 REST API

- **FR-090:** Expose versioned REST endpoints through FastAPI.
- **FR-091:** Validate requests and return consistent error responses.
- **FR-092:** Support asynchronous jobs for recorded-video analysis.
- **FR-093:** Document endpoints with OpenAPI/Swagger.
- **FR-094:** Keep camera capture in the client; send only required session events/results to the backend. A future streaming transport may be added if required and validated.

#### Proposed endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/sessions` | Create live or recorded session |
| POST | `/api/v1/sessions/{id}/video` | Upload recorded video |
| POST | `/api/v1/sessions/{id}/analyze` | Start recorded analysis |
| POST | `/api/v1/sessions/{id}/start` | Start a live session |
| POST | `/api/v1/sessions/{id}/events` | Submit live rep/observation events |
| POST | `/api/v1/sessions/{id}/finish` | End live session and generate summary |
| GET | `/api/v1/sessions/{id}` | Get session status and metadata |
| GET | `/api/v1/sessions/{id}/analysis` | Get structured analysis |
| POST | `/api/v1/sessions/{id}/chat` | Send coach message |
| GET | `/api/v1/sessions/{id}/chat` | Retrieve chat history |
| POST | `/api/v1/sessions/{id}/avatar` | Request avatar output, if supported |
| DELETE | `/api/v1/sessions/{id}` | Delete session and associated data |
| GET | `/health` | Health check |

The live `/events` endpoint should receive compact events or periodic summaries, not every raw camera frame. If browser-side capture is not used, a separate low-latency streaming design must be evaluated before implementation.

#### Illustrative analysis response

```json
{
  "session_id": "sess_123",
  "mode": "recorded",
  "status": "completed",
  "exercise": "bodyweight_squat",
  "rep_count": 8,
  "tracking_quality": {
    "status": "usable",
    "notes": ["Required landmarks visible in most frames"]
  },
  "observations": [
    {
      "id": "obs_001",
      "category": "depth",
      "label": "Squat depth may be limited",
      "evidence": {
        "metric": "estimated_knee_angle",
        "value": 105,
        "unit": "degrees"
      },
      "confidence": 0.78,
      "severity": "medium"
    }
  ],
  "limitations": [
    "A 2D side-view estimate cannot fully assess three-dimensional movement."
  ]
}
```

This payload is illustrative. Define and validate all enums and measurement semantics before implementation.

### 5.11 Session history and progress

- **FR-100:** Retrieve previous sessions.
- **FR-101:** Compare like-for-like sessions only when exercise, camera view, and measurement method are sufficiently consistent.
- **FR-102:** Show trends without claiming improvement when recording conditions differ materially.
- **FR-103:** Allow users to delete their session data.

---

## 6. Non-Functional Requirements

### Performance

- Live pose processing should target a usable, stable frame rate on the selected development hardware; measure actual performance rather than claiming a fixed rate in advance.
- Local rep counting and simple feedback should not wait for LLM inference.
- LLM calls should be event-driven, bounded by timeouts, and rate-limited.
- Recorded analysis should report job status.
- Avatar output should not block access to text feedback.
- Record frame-processing time, end-to-end feedback latency, and provider latency.

### Reliability

- A failed Groq call must not erase a completed analysis.
- A failed avatar call must not break the chatbot.
- Camera disconnection must end or pause tracking safely and visibly.
- Analysis jobs must have explicit states and recoverable error handling.
- Log correlation/session IDs without secrets or unnecessary personal data.

### Security and privacy

- Validate uploads and enforce file limits.
- Store secrets outside source control.
- Restrict session access.
- Use HTTPS in deployment.
- Obtain consent before camera/video processing and third-party data sharing.
- Define video retention and deletion policies.
- Prefer local frame processing for live mode.
- Do not send raw video to Groq.
- Send only minimum necessary text or supported payloads to external providers.
- Do not expose private video URLs or provider credentials in API responses.
- Add authentication and rate limiting before public deployment.

### Maintainability

- Use typed Python models and clear service interfaces.
- Keep exercise logic separate by exercise.
- Keep LLM and avatar providers replaceable.
- Test movement calculations, API contracts, prompt behaviour, and failure paths.
- Pin dependencies and document setup.

### Accessibility and usability

- Use supportive, non-judgemental language.
- Do not rely on colour alone for feedback.
- Provide text alternatives for audio/avatar output.
- Allow audio feedback to be muted.
- Explain camera setup and analysis limitations.

---

## 7. Proposed Technical Architecture

### 7.1 Technology stack

| Layer | Proposed technology | Responsibility |
|---|---|---|
| Main language | Python | Backend, analysis, orchestration |
| API | FastAPI | REST endpoints and OpenAPI |
| Schemas | Pydantic | Request/response validation |
| Camera/video | OpenCV | Frame capture, decoding, annotation |
| Pose estimation | MediaPipe Pose or a maintained compatible alternative | Body landmarks |
| Numerical analysis | NumPy | Angles, smoothing, features |
| LLM | Groq API | Coaching explanations and chatbot |
| Chat orchestration | Python service layer; optional LangChain only if useful | Prompt/context flow |
| Database | SQLite for local MVP; PostgreSQL for deployment | Sessions, results, chat metadata |
| ORM | SQLAlchemy | Database access |
| Background jobs | Prototype: background task; scale: Redis + Celery/RQ | Recorded analysis jobs |
| Avatar | Beyond Presence API/SDK, subject to verification | Avatar presentation |
| Tests | pytest, httpx | Unit and API tests |
| Packaging | Docker | Reproducible environment |
| UI | Streamlit for Python-first prototype, or a separate web client | Camera, upload, results, chat, avatar |

**Live browser camera note:** A browser-based UI may use browser camera access and pass frames to a Python processing service, or run a compatible client-side capture component. OpenCV can process frames in Python, but it does not by itself grant a browser application camera permission. Choose and document the capture/transport design during the first live-mode technical spike.

### 7.2 Architecture overview

```text
                         USER
                           |
                     Web Application
                           |
              +------------+------------+
              |                         |
        LIVE COACHING             RECORDED ANALYSIS
              |                         |
        Camera Capture               Video Upload
              |                         |
        Frame Transport             Validation
              |                         |
              +------------+------------+
                           |
                    Python Analysis
                           |
                   Pose Estimation
                           |
                Movement Feature Engine
                           |
                 Exercise Rules / Reps
                           |
              +------------+-------------+
              |                          |
        Live Feedback              Session Result
       (local, fast)                      |
              |                          |
              +-------------+------------+
                            |
                     Coach Service
                            |
                     Groq LLM API
                            |
                  Validated Coach Reply
                            |
                 +----------+----------+
                 |                     |
              Text Chat          Beyond Presence
                                 (optional avatar)
```

### 7.3 Suggested project structure

```text
livefit-ai/
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── routes/
│   │   │   ├── sessions.py
│   │   │   ├── live.py
│   │   │   ├── analysis.py
│   │   │   ├── chat.py
│   │   │   └── avatar.py
│   │   └── dependencies.py
│   ├── core/
│   │   ├── config.py
│   │   ├── logging.py
│   │   └── security.py
│   ├── schemas/
│   │   ├── session.py
│   │   ├── analysis.py
│   │   └── chat.py
│   ├── services/
│   │   ├── camera_service.py
│   │   ├── video_service.py
│   │   ├── pose_service.py
│   │   ├── movement_service.py
│   │   ├── rep_counter.py
│   │   ├── analysis_service.py
│   │   ├── feedback_service.py
│   │   ├── coach_service.py
│   │   └── avatar_service.py
│   ├── exercises/
│   │   └── squat/
│   │       ├── features.py
│   │       ├── state_machine.py
│   │       ├── rules.py
│   │       └── config.py
│   ├── providers/
│   │   ├── llm/
│   │   │   ├── base.py
│   │   │   └── groq_provider.py
│   │   └── avatar/
│   │       ├── base.py
│   │       └── beyond_presence.py
│   ├── repositories/
│   └── prompts/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── data/
│   ├── sample_videos/
│   └── processed/
├── docs/
├── scripts/
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

Do not commit API keys, private workout videos, generated private media, or local database files.

---

## 8. LLM Design and Safety

### 8.1 Separation of responsibilities

| Task | Component |
|---|---|
| Capture camera frames | UI/camera component |
| Detect landmarks | Pose-estimation component |
| Calculate joint angles | Deterministic Python logic |
| Count repetitions | Exercise-specific state machine |
| Apply movement checks | Validated rules/model |
| Give immediate live cues | Local feedback service |
| Explain findings | Groq LLM |
| Answer session questions | Chat orchestrator + Groq |
| Present coach as avatar | Beyond Presence integration |

### 8.2 Coach prompt requirements

The coach must:
- Be supportive and educational.
- Use supplied session data for claims about the user's performance.
- Never fabricate measurements or observations.
- Explain uncertainty and camera limitations.
- Give one or two actionable cues at a time.
- Avoid shaming, extreme advice, and medical diagnosis.
- Label general education separately from session-specific findings.
- Encourage appropriate professional assessment for pain or injury concerns.

### 8.3 LLM evaluation

Build a test set with:
- Questions answerable from analysis JSON.
- Questions not answerable from analysis JSON.
- Safety-sensitive questions.
- Prompt-injection attempts.
- Conflicting user claims versus measured session data.

Measure:
- Factual consistency with analysis.
- Unsupported-claim rate.
- Correct abstention.
- Safety adherence.
- Latency and token usage.

---

## 9. Data Model

### User
- `id`
- `email` (optional for anonymous MVP)
- `created_at`

### WorkoutSession
- `id`
- `user_id`
- `mode` (`live` or `recorded`)
- `exercise_type`
- `status`
- `video_storage_key` (nullable for live sessions without recording)
- `started_at`
- `completed_at`
- `created_at`

### AnalysisResult
- `id`
- `session_id`
- `rep_count`
- `tracking_quality`
- `observations_json`
- `metrics_json`
- `limitations_json`
- `analysis_version`
- `created_at`

### ChatMessage
- `id`
- `session_id`
- `role`
- `content`
- `provider`
- `model`
- `created_at`

### AvatarJob
- `id`
- `session_id`
- `provider`
- `status`
- `provider_job_id`
- `output_reference`
- `created_at`

Store only what is needed. Define access, retention, and deletion behaviour before storing real user videos.

---

## 10. UX Requirements

### Main screens

1. **Dashboard:** product explanation and two clear actions: Live Coaching and Analyse Recorded Video.
2. **Exercise setup:** choose supported exercise and view camera/framing instructions.
3. **Live coaching:** camera preview, pose overlay, rep counter, tracking state, concise feedback, pause/end controls, and mute control.
4. **Recorded upload:** file selection, validation, progress, and processing status.
5. **Results:** rep count, observations, evidence, confidence, limitations, and annotated frames where available.
6. **AI coach:** session-aware chat and suggested questions.
7. **Avatar coach:** optional Beyond Presence presentation.
8. **History:** previous sessions and comparable trends.
9. **Privacy controls:** delete session and video data.

### Feedback tone

Prefer:
- “Your video suggests…”
- “Tracking is uncertain from this angle.”
- “Try focusing on…”
- “Move back so your full body is visible.”

Avoid:
- “Your form is dangerous” without validated evidence.
- “You will get injured.”
- “This is the perfect squat.”

---

## 11. Testing and Quality Strategy

### Live-mode tests

- Camera permission denied and camera disconnected.
- Landmark tracking loss and recovery.
- Rep-count accuracy against manually labelled live clips.
- Feedback event cooldown and duplicate-cue prevention.
- Frame-processing latency on target hardware.
- Performance under different lighting and camera positions.

### Recorded-mode tests

- Valid and invalid files.
- Known sample clips with manually labelled reps.
- Landmark visibility and missing-frame cases.
- Angle calculations using synthetic coordinates.
- Occlusion, camera movement, and poor lighting.
- Rep-count error and technique-rule false positives/negatives.

### LLM and provider tests

- Correct explanation of supplied metrics.
- No invented rep counts or angles.
- Appropriate abstention when data is absent.
- Safe handling of pain/injury questions.
- Prompt-injection attempts.
- Groq timeout, rate-limit, and malformed-output handling.
- Beyond Presence failure and fallback to text.

### Proposed initial quality targets

These are targets to evaluate, not claims of achieved performance.

| Metric | Initial target |
|---|---|
| Rep-count accuracy | At least 90% within ±1 rep on a defined labelled test set |
| LLM grounded-answer rate | At least 95% on a curated answerable-question test set |
| Critical fabricated measurements | 0 in the release evaluation set |
| Live feedback | Stable and useful on the selected development hardware; record measured latency and FPS |
| Provider fallback | Core analysis and text coach remain available when avatar fails |
| Core logic test coverage | Aim for 80%, alongside scenario-based evaluation |

Do not advertise these targets as achieved until measured results support them.

---

## 12. Risks, Dependencies, and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Pose tracking fails due to angle or occlusion | Misleading feedback | Camera guidance, confidence thresholds, abstention |
| 2D pose cannot represent full 3D movement | Overconfident assessment | Restrict claims and disclose limitations |
| Live processing is slow on user hardware | Delayed cues | Optimise frame sampling, avoid unnecessary inference, benchmark |
| Rule thresholds are too generic | False flags | Exercise-specific validation and configurable thresholds |
| Groq rate limits/model changes | Chat interruption | Configurable model, bounded retries, graceful fallback |
| Beyond Presence does not support assumed live interaction | Avatar feature delay | Verify API early and isolate provider |
| Avatar latency is high | Poor live experience | Use avatar for selected responses; keep immediate cues local |
| Video privacy concerns | Loss of trust | Consent, retention controls, deletion, minimal sharing |
| LLM generates unsafe advice | User harm | Grounding, output checks, safety tests, clear boundaries |

### External dependencies to verify

- Groq account, API key, current models, rate limits, pricing/free-tier terms.
- Beyond Presence API/SDK, access, interaction modes, streaming, pricing, and terms.
- Pose library compatibility with the chosen Python version and OS.
- Video codec support.
- Camera access and frame-transport design for the chosen UI.
- Hosting and storage requirements.

---

## 13. Development Milestones

| Milestone | Deliverable | Exit condition |
|---|---|---|
| M1 — Foundation | Python environment, FastAPI, config, logging, tests | App starts and health endpoint works |
| M2 — Pose pipeline | Camera/video frame input and pose landmarks | Landmarks extracted from sample frames |
| M3 — Squat engine | Angles, movement phases, rep state machine | Results checked against labelled clips |
| M4 — Live mode | Camera workflow, live overlay, rep count, local cues | User can complete a live squat session |
| M5 — Recorded mode | Upload, validation, processing, report | User can analyse a recorded squat clip |
| M6 — Shared results | Common schema and persistence | Both modes return consistent structured results |
| M7 — Groq coach | Provider wrapper and grounded explanations | Coach passes grounding and safety tests |
| M8 — Chatbot | Session-aware chat UI and endpoint | Follow-up questions use correct session context |
| M9 — Avatar | Beyond Presence integration spike and supported flow | Verified avatar output works, or blocker/fallback is documented |
| M10 — Quality/deployment | Docker, documentation, monitoring, privacy controls | Reproducible end-to-end demo |

**Recommended order:** establish pose estimation and the squat movement engine first; then prove both live and recorded workflows; then add Groq chatbot and Beyond Presence. This ensures the project has genuine engineering value independent of external provider availability.

---

## 14. MVP Acceptance Criteria

- [ ] Dashboard offers both Live Coaching and Recorded Video Analysis.
- [ ] User can start and end a live camera session.
- [ ] Live mode displays tracking status and pose landmarks or a clear tracking failure.
- [ ] Live mode counts supported squat repetitions.
- [ ] Live mode provides validated, non-repetitive visual feedback.
- [ ] User can upload a supported recorded squat video.
- [ ] Recorded mode validates the clip and returns clear errors for unsuitable input.
- [ ] Both modes produce a shared structured analysis result.
- [ ] Results include evidence, confidence, and limitations.
- [ ] Groq explains analysis without inventing measurements in the evaluation suite.
- [ ] User can ask session-specific questions in the chatbot.
- [ ] Core analysis and text coaching survive avatar-provider failure.
- [ ] API documentation and setup instructions are available.
- [ ] Secrets are excluded from source control.
- [ ] User can delete session data.
- [ ] Tests cover the core movement logic, API, and provider failure paths.
- [ ] A demo shows both live and recorded workflows.

Beyond Presence avatar output is an integration milestone dependent on verified provider capabilities. The project remains functional without it.

---

## 15. Resume and Portfolio Positioning

### Project title

**LiveFit AI — Live Fitness Coach & Form Analyzer**

### Suggested resume description

Update these bullets only after the corresponding functionality has been implemented and tested.

- Built a Python-based fitness coaching application supporting live camera-based exercise tracking and recorded-video form analysis using computer vision and pose estimation.
- Developed FastAPI endpoints for session management, video ingestion, movement-analysis results, and session-aware chatbot interactions.
- Integrated Groq-hosted LLM inference to generate grounded coaching explanations from structured computer-vision observations.
- Designed an optional Beyond Presence avatar integration to present conversational feedback through a virtual fitness coach.
- Implemented repetition counting, confidence-aware feedback, automated tests, and graceful handling of external AI-provider failures.

### Portfolio evidence recruiters should see

- GitHub repository with a clean architecture.
- Demo video showing both live and recorded modes.
- Architecture diagram and clear explanation of component responsibilities.
- OpenAPI/Swagger documentation.
- Example API request/response payloads.
- Tests and measured evaluation results.
- Explanation of how the LLM is grounded in analysis results.
- Documented Beyond Presence integration and fallback behaviour.

Do not claim real-time avatar interaction, model accuracy, production scale, or injury prevention unless implemented and validated.

---

## 16. Final Product Decisions

| Decision | Final choice |
|---|---|
| Product name | **LiveFit AI — Live Fitness Coach & Form Analyzer** |
| Main language | Python |
| Backend | FastAPI |
| Product modes | Live camera coaching + recorded-video analysis |
| Initial exercise | Bodyweight squat |
| Pose estimation | MediaPipe Pose or a compatible maintained alternative |
| Video processing | OpenCV |
| LLM provider | Groq |
| Chatbot | Session-aware, grounded AI coach |
| Avatar provider | Beyond Presence, subject to API verification |
| Live feedback | Local Python movement logic; optional audio |
| Database | SQLite for local MVP; PostgreSQL for deployment |
| UI | Python-first prototype, with a camera-capable web interface |
| Initial storage | Local development storage |
| Deployment | Dockerised local demo, then hosted deployment |

---

## 17. Definition of Done

A feature is complete only when it has:
- Implemented code in the appropriate module.
- Input validation and useful error handling.
- Unit or integration tests.
- Updated API/schema documentation.
- No committed secrets.
- A reproducible demonstration.
- Known limitations documented.

**Final product standard:** A recruiter should be able to clone the repository, follow the README, run the application, try a live squat session, upload a recorded squat video, inspect both analysis results, ask the AI coach a question, and understand how Python, computer vision, Groq, APIs, and the optional Beyond Presence avatar work together.
