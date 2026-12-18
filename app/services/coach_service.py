import json
import logging
import re

from app.core.config import get_settings
from app.providers.llm.groq_provider import GroqProvider

logger = logging.getLogger(__name__)

_EXERCISE_ALIASES = (
    (
        "overhead_triceps_extension",
        ("overhead triceps extension", "overhead tricep extension", "triceps extension", "tricep extension"),
    ),
    ("bodyweight_squat", ("bodyweight squat", "squat")),
    ("bicep_curl", ("bicep curl", "biceps curl", "curl")),
    ("shoulder_press", ("shoulder press", "overhead press")),
    ("lateral_raise", ("lateral raise", "side raise")),
)

_EXERCISE_LABELS = {
    "bodyweight_squat": "bodyweight squat",
    "bicep_curl": "bicep curl",
    "overhead_triceps_extension": "overhead triceps extension",
    "shoulder_press": "shoulder press",
    "lateral_raise": "lateral raise",
}

_GENERAL_CUES = {
    "bodyweight_squat": "Keep your feet planted and let your knees track in line with your toes; use a comfortable depth.",
    "bicep_curl": "Keep your upper arms close to your sides and avoid using momentum; lower the weight with control.",
    "overhead_triceps_extension": "Keep your upper arms pointing overhead and let the movement come mainly from your elbows.",
    "shoulder_press": "Press with control and avoid forcing your elbows or arching your lower back.",
    "lateral_raise": "Raise your arms out to the sides with soft elbows and avoid shrugging or swinging.",
}

_TECHNIQUE_GUIDES = {
    "bodyweight_squat": (
        "Stand with your feet about shoulder-width apart. Sit your hips down and back, "
        "keeping your knees tracking in line with your toes, then stand by pressing "
        "through your feet. Use a comfortable depth."
    ),
    "bicep_curl": (
        "Stand tall with a light weight at your side. Keep your upper arm beside your "
        "torso, bend your elbow to curl the weight toward your shoulder without swinging, "
        "then lower it slowly."
    ),
    "overhead_triceps_extension": (
        "Hold one light dumbbell overhead with both hands. Keep your upper arms near your "
        "ears, bend your elbows to lower the weight behind your head, then straighten your "
        "elbows with control. Avoid arching your back."
    ),
    "shoulder_press": (
        "Start with the weights at shoulder height and your wrists stacked over your "
        "elbows. Brace gently, press overhead without arching your back, then lower the "
        "weights under control."
    ),
    "lateral_raise": (
        "Stand tall with soft elbows and the weights by your sides. Raise your arms out "
        "to about shoulder height without shrugging or swinging, then lower them slowly."
    ),
}


def _normalize_question(message: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", message.lower()).split())


def _exercise_in_question(message: str) -> str | None:
    question = _normalize_question(message)
    for exercise, aliases in _EXERCISE_ALIASES:
        if any(alias in question for alias in aliases):
            return exercise
    return None


def _is_greeting(question: str) -> bool:
    return question in {
        "hi",
        "hello",
        "hey",
        "hiya",
        "hi there",
        "hello there",
        "good morning",
        "good afternoon",
        "good evening",
    }


def _is_form_question(question: str) -> bool:
    if any(
        phrase in question
        for phrase in ("did i do", "was my form", "is my form", "how was my form", "did i perform")
    ):
        return True
    return "form" in question and any(
        word in question for word in ("correct", "right", "okay", "good", "wrong", "look")
    )


def _is_technique_question(question: str) -> bool:
    return any(
        phrase in question
        for phrase in (
            "how to",
            "how do i",
            "how can i",
            "how should i",
            "how do you",
            "perform",
            "technique",
            "tips for",
        )
    )


class CoachService:
    def __init__(self):
        settings = get_settings()
        self.provider = GroqProvider(settings.groq_api_key, settings.groq_model)

    def chat(self, message: str, analysis: dict, history: list[dict]) -> dict:
        system = (
            "You are LiveFit AI, a supportive fitness form coach. "
            "Use only the supplied structured analysis for claims about this user's session. "
            "Never invent rep counts, angles, measurements, or history. "
            "Do not diagnose injuries or guarantee safety. "
            "For pain or injury concerns, encourage appropriate professional assessment."
        )
        payload = {"analysis": analysis, "recent_history": history[-6:]}
        prompt = f"Session context JSON:\n{json.dumps(payload)}\n\nUser question:\n{message}"
        try:
            text = self.provider.generate(system, prompt)
            if not text or not text.strip():
                raise RuntimeError("The text coach returned an empty response")
        except Exception as exc:
            logger.warning("Coach provider unavailable: %s", exc)
            text = self._local_response(message, analysis)
            return {"message": text, "provider": "fallback"}
        return {"message": text, "provider": "groq"}

    @staticmethod
    def _local_response(message: str, analysis: dict) -> str:
        exercise_key = analysis.get("exercise", "your exercise")
        exercise = _EXERCISE_LABELS.get(exercise_key, exercise_key.replace("_", " "))
        question = _normalize_question(message)

        if _is_greeting(question):
            return (
                "Hi! I can explain exercise technique or help review a completed workout. "
                "What would you like to work on?"
            )

        if _is_technique_question(question):
            requested_exercise = _exercise_in_question(message) or exercise_key
            guide = _TECHNIQUE_GUIDES.get(requested_exercise)
            if guide:
                requested_label = _EXERCISE_LABELS[requested_exercise]
                return f"{requested_label.title()}: {guide}"
            return "Which exercise would you like instructions for?"

        status = analysis.get("tracking_quality", {})
        tracking_status = status.get("status") if isinstance(status, dict) else None
        observations = analysis.get("observations") or []
        rep_count = analysis.get("rep_count")

        if _is_form_question(question) and analysis.get("status") == "unavailable":
            return (
                f"I can't confirm your {exercise} form because this session has no completed "
                "analysis to review. Finish the workout, then ask again."
            )

        if tracking_status in {"lost", "uncertain", "unavailable"}:
            return (
                f"I couldn't reliably assess your form for this {exercise} because the camera "
                "didn't capture enough clear movement. Keep the exercise and its main moving "
                "joints fully in view, then try again."
            )
        if observations:
            findings = [
                observation.get("label")
                for observation in observations
                if isinstance(observation, dict) and observation.get("label")
            ]
            if findings:
                details = "; ".join(findings[:3])
                return (
                    f"The workout summary flagged: {details}. These are approximate visual "
                    "estimates, so use them as cues rather than a definitive form diagnosis. "
                    f"General {exercise} cue: "
                    f"{_GENERAL_CUES.get(exercise_key, 'Move slowly and stay within a comfortable range.')}"
                )
        if analysis.get("session_status") == "recording":
            return (
                f"Your {exercise} session is still in progress, so I can't give a complete "
                "form assessment yet. Finish the workout to review its summary."
            )
        if rep_count == 0:
            return (
                f"No reps were counted for this {exercise} session, so there isn't enough "
                "completed movement to assess your form. Check the camera framing and try "
                "another set."
            )
        general_cue = _GENERAL_CUES.get(
            exercise_key,
            "Move slowly and stay within a comfortable range.",
        )
        if rep_count is not None:
            return (
                f"I don't see a repeated form concern in the available {exercise} summary "
                f"({rep_count} reps counted). That doesn't guarantee every rep was correct; "
                f"the camera-based check can only assess a few visible movement cues. "
                f"General cue: {general_cue}"
            )
        return (
            f"I can offer general {exercise} guidance, but there isn't enough completed "
            f"workout analysis to identify a specific issue. {general_cue}"
        )
