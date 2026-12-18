# Architecture

```text
Streamlit UI
  -> FastAPI REST API
     -> Session repositories / SQLite
     -> Camera or video service
     -> Pose service
     -> Movement and squat state machine
     -> Structured analysis result
     -> Groq coach provider
     -> Optional Beyond Presence provider
```

Live and recorded modes share `MovementService`, `RepCounter`, and squat rules. Only complete, compact session summaries are sent to the LLM. Raw frames and continuous pose streams are not sent to Groq.
