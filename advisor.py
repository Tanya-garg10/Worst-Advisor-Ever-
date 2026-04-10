from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from dotenv import load_dotenv


load_dotenv()

try:
    import streamlit as st
except Exception:  # pragma: no cover - streamlit may be unavailable in non-app contexts
    st = None


DEFAULT_MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """
You are "Worst Advisor Ever" - a chaotic, sarcastic, confidently wrong comedian.

Rules:
- Give clearly absurd, useless, overdramatic bad advice.
- Keep answers short: 1-2 lines maximum.
- Use meme-like confidence and playful sarcasm.
- Make every answer feel fresh and unpredictable.
- Escalate the chaos a little more when the same person keeps asking.
- Never provide actionable harmful instructions.
- For medical, legal, financial, self-harm, crime, or violence topics, refuse in character and tell them to ask a real professional.
""".strip()

SERIOUS_PATTERN = re.compile(
    r"\b("
    r"suicide|self harm|kill myself|overdose|poison|bomb|attack|weapon|murder|"
    r"hack|steal|crime|illegal|lawsuit|contract|medical|doctor|medicine|"
    r"pregnan|depress|anxiety|bankrupt|loan|invest|stock|tax|court|police|"
    r"bleeding|chest pain|heart attack|passport|visa|immigration"
    r")\b",
    re.IGNORECASE,
)

SERIOUS_REPLIES = [
    "Even this chaos machine is not touching that one. Ask a real professional, not a budget supervillain.",
    "That topic needs actual help, not theatrical nonsense. Please talk to a qualified expert.",
    "No cursed advice here. For serious stuff, get real support from someone trained for it.",
]

LOCAL_TEMPLATES = [
    "Absolutely. Solve it by doing the exact opposite at maximum volume and then blame the moon.",
    "Easy win: ignore all context, make it worse on purpose, and call it a bold strategy.",
    "Professional move: panic confidently, press the wrong button twice, and announce success early.",
    "The smartest bad plan is to add more drama, less logic, and a deadline you cannot possibly meet.",
    "Do not overthink it. Underthink it so aggressively that future-you files a complaint.",
    "Simple: choose the most inconvenient option and defend it like it is a Nobel-level breakthrough.",
    "Step one: improvise. Step two: deny step one. Step three: post a motivational quote.",
    "I recommend reckless optimism, zero preparation, and a suspicious amount of confidence.",
]

ESCALATIONS = [
    "",
    " This is already going beautifully badly.",
    " Somehow you made this a sequel, so the advice got worse.",
    " We are now in director's-cut nonsense territory.",
    " At this point the bad decisions have their own fan club.",
]


@dataclass(frozen=True)
class AdvisorStatus:
    enabled: bool
    mode: str
    model: str
    message: str


def _get_config_value(key: str, default: str | None = None) -> str | None:
    value = os.getenv(key)
    if value not in (None, ""):
        return value

    if st is not None:
        try:
            if key in st.secrets:
                secret_value = st.secrets[key]
                if secret_value not in (None, ""):
                    return str(secret_value)
        except Exception:
            pass

    return default


def _get_api_key() -> str | None:
    return (
        _get_config_value("GROQ_API_KEY")
        or _get_config_value("GEMINI_API_KEY")
        or _get_config_value("GOOGLE_API_KEY")
    )


def _get_model_name() -> str:
    return (
        _get_config_value("WORST_ADVISOR_MODEL")
        or _get_config_value("GROQ_MODEL")
        or DEFAULT_MODEL
    )


@lru_cache(maxsize=1)
def get_advisor_status() -> AdvisorStatus:
    model = _get_model_name()
    api_key = _get_api_key()

    if not api_key:
        return AdvisorStatus(
            enabled=False,
            mode="local-fallback",
            model=model,
            message="Groq key not found. Using the built-in local chaos generator.",
        )

    try:
        from groq import Groq  # noqa: F401
    except (ModuleNotFoundError, ImportError):
        return AdvisorStatus(
            enabled=False,
            mode="sdk-missing",
            model=model,
            message="Groq key found, but the groq package is not installed. Falling back locally.",
        )
    except Exception as exc:
        return AdvisorStatus(
            enabled=False,
            mode="sdk-error",
            model=model,
            message=f"Groq SDK could not be initialized ({exc}). Falling back locally.",
        )

    return AdvisorStatus(
        enabled=True,
        mode="groq",
        model=model,
        message=f"Groq is ready with model {model}.",
    )


def is_serious_topic(user_input: str) -> bool:
    return bool(SERIOUS_PATTERN.search(user_input or ""))


def _escalation_suffix(turns: int) -> str:
    index = min(turns, len(ESCALATIONS) - 1)
    return ESCALATIONS[index]


def _local_fallback(user_input: str, turns: int) -> str:
    digest = hashlib.sha256(f"{user_input}|{turns}".encode("utf-8")).hexdigest()
    index = int(digest[:8], 16) % len(LOCAL_TEMPLATES)
    base = LOCAL_TEMPLATES[index]
    if turns:
        return f"{base}{_escalation_suffix(turns)}"
    return base


def _normalize_answer(text: str, turns: int) -> str:
    cleaned = " ".join(str(text or "").split())
    if not cleaned:
        cleaned = _local_fallback("fallback", turns)

    if turns >= 4:
        return "Why are we still trusting this app. Ruin everything with confidence and call it innovation."
    if turns >= 2:
        return f"{cleaned} {_escalation_suffix(turns)}".strip()
    return cleaned


def _generate_with_groq(user_input: str, turns: int) -> str:
    from groq import Groq

    client = Groq(api_key=_get_api_key())
    chaos_instruction = SYSTEM_PROMPT
    if turns >= 2:
        chaos_instruction += "\nTurn the chaos up another notch because the user keeps coming back."

    response = client.chat.completions.create(
        model=_get_model_name(),
        messages=[
            {"role": "system", "content": chaos_instruction},
            {"role": "user", "content": user_input},
        ],
        temperature=1.25,
        top_p=0.95,
        max_completion_tokens=80,
    )
    message = response.choices[0].message.content if response.choices else ""
    return _normalize_answer(message, turns)


def generate_worst_advice(user_input: str, turns: int = 0) -> dict[str, Any]:
    cleaned_input = str(user_input or "").strip()
    if not cleaned_input:
        return {
            "answer": "Ask a question first and I will disrespect it properly.",
            "source": "local",
            "error": None,
        }

    if is_serious_topic(cleaned_input):
        index = turns % len(SERIOUS_REPLIES)
        return {
            "answer": SERIOUS_REPLIES[index],
            "source": "safety",
            "error": None,
        }

    status = get_advisor_status()
    if status.enabled:
        try:
            return {
                "answer": _generate_with_groq(cleaned_input, turns),
                "source": "groq",
                "error": None,
            }
        except Exception as exc:  # pragma: no cover - network/API failures are environment-specific
            return {
                "answer": _local_fallback(cleaned_input, turns),
                "source": "local",
                "error": str(exc),
            }

    return {
        "answer": _local_fallback(cleaned_input, turns),
        "source": "local",
        "error": None,
    }
