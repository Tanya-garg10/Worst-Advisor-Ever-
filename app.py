from __future__ import annotations

import html
import random

import streamlit as st

from advisor import generate_worst_advice, get_advisor_status


st.set_page_config(page_title="Worst Advisor Ever", layout="wide")

SAMPLE_QUESTIONS = [
    "How do I prepare for an interview?",
    "How should I apologize after being late?",
    "What is the best way to study one night before exams?",
    "How do I impress my project mentor?",
    "How can I become more productive tomorrow?",
]


def inject_styles() -> None:
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=DM+Serif+Display:ital@0;1&display=swap');

            .stApp {
                background:
                    radial-gradient(circle at top left, rgba(255, 105, 80, 0.18), transparent 28%),
                    radial-gradient(circle at top right, rgba(255, 214, 102, 0.16), transparent 24%),
                    linear-gradient(160deg, #120b0b 0%, #271414 45%, #3a1a10 100%);
                color: #fff4e6;
            }

            .hero-card, .panel-card, .history-card {
                background: linear-gradient(180deg, rgba(39, 18, 18, 0.92), rgba(24, 10, 10, 0.94));
                border: 1px solid rgba(255, 181, 126, 0.22);
                border-radius: 24px;
                padding: 1.25rem 1.35rem;
                box-shadow: 0 18px 60px rgba(0, 0, 0, 0.28);
            }

            .hero-card {
                padding: 1.5rem 1.6rem;
                background:
                    radial-gradient(circle at top right, rgba(255, 196, 107, 0.12), transparent 30%),
                    linear-gradient(180deg, rgba(59, 22, 22, 0.96), rgba(20, 7, 7, 0.96));
            }

            .eyebrow {
                font-family: "Space Grotesk", sans-serif;
                text-transform: uppercase;
                letter-spacing: 0.16em;
                font-size: 0.76rem;
                color: #ffbf69;
                margin-bottom: 0.65rem;
            }

            .hero-title {
                font-family: "DM Serif Display", serif;
                font-size: 3rem;
                line-height: 0.95;
                color: #fff3dc;
                margin-bottom: 0.75rem;
            }

            .hero-copy, .panel-copy, .history-copy {
                font-family: "Space Grotesk", sans-serif;
                color: #f7d7bf;
                line-height: 1.55;
            }

            .answer-card {
                background: linear-gradient(180deg, rgba(255, 191, 105, 0.16), rgba(255, 105, 80, 0.18));
                border: 1px solid rgba(255, 191, 105, 0.28);
                border-radius: 22px;
                padding: 1rem 1.1rem;
                margin-top: 1rem;
            }

            .answer-label {
                font-family: "Space Grotesk", sans-serif;
                text-transform: uppercase;
                letter-spacing: 0.12em;
                font-size: 0.72rem;
                color: #ffd38c;
                margin-bottom: 0.45rem;
            }

            .answer-text {
                font-family: "DM Serif Display", serif;
                font-size: 1.6rem;
                line-height: 1.15;
                color: #fff7ea;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_state() -> None:
    st.session_state.setdefault("question_input", "")
    st.session_state.setdefault("latest_answer", "")
    st.session_state.setdefault("latest_source", "")
    st.session_state.setdefault("advisor_turns", 0)
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("pending_question_input", None)


def reset_chaos() -> None:
    st.session_state.latest_answer = ""
    st.session_state.latest_source = ""
    st.session_state.advisor_turns = 0
    st.session_state.history = []
    st.session_state.pending_question_input = ""


def use_random_prompt() -> None:
    st.session_state.pending_question_input = random.choice(SAMPLE_QUESTIONS)


def apply_pending_question_input() -> None:
    pending_value = st.session_state.get("pending_question_input")
    if pending_value is not None:
        st.session_state.question_input = pending_value
        st.session_state.pending_question_input = None


def render_sidebar() -> None:
    status = get_advisor_status()
    st.sidebar.title("Worst Advisor Ever")
    st.sidebar.caption("Groq-powered chaos with a local fallback.")
    if status.enabled:
        st.sidebar.success(status.message)
    else:
        st.sidebar.info(status.message)

    st.sidebar.metric("Chaos Streak", st.session_state.advisor_turns)
    st.sidebar.metric("Mode", status.mode)

    st.sidebar.markdown("### Quick prompts")
    for sample in SAMPLE_QUESTIONS:
        if st.sidebar.button(sample, use_container_width=True):
            st.session_state.question_input = sample

    side_a, side_b = st.sidebar.columns(2)
    if side_a.button("Surprise me", use_container_width=True):
        use_random_prompt()
    if side_b.button("Reset", use_container_width=True):
        reset_chaos()

    with st.sidebar.expander("Safety note"):
        st.write(
            "This app only does parody. Serious topics like medical, legal, financial, violence, "
            "or self-harm get a refusal instead of joke advice."
        )


def render_header() -> None:
    st.markdown(
        """
        <div class="hero-card">
            <div class="eyebrow">Chaotic Prompt Lab</div>
            <div class="hero-title">Worst Advisor Ever</div>
            <div class="hero-copy">
                Ask a question, get hilariously terrible guidance, and watch the app become more unhinged
                the more you keep trusting it. No Hindsight. No memory bank. Just pure dramatic nonsense.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_controls() -> None:
    left_col, right_col = st.columns([1.7, 1])

    with left_col:
        st.markdown(
            """
            <div class="panel-card">
                <div class="eyebrow">Ask For Bad Advice</div>
                <div class="panel-copy">
                    Keep it harmless and silly for the funniest results.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("advisor-form"):
            st.text_area(
                "Your question",
                key="question_input",
                placeholder="How do I prepare for my presentation tomorrow?",
                height=150,
            )
            form_a, form_b = st.columns(2)
            generate = form_a.form_submit_button("Generate worst advice", use_container_width=True)
            surprise = form_b.form_submit_button("Random prompt", use_container_width=True)

        if surprise:
            use_random_prompt()
            st.rerun()

        if generate:
            result = generate_worst_advice(
                st.session_state.question_input,
                turns=st.session_state.advisor_turns,
            )
            st.session_state.latest_answer = result["answer"]
            st.session_state.latest_source = result["source"]
            st.session_state.advisor_turns += 1
            st.session_state.history.insert(
                0,
                {
                    "question": st.session_state.question_input.strip(),
                    "answer": result["answer"],
                    "source": result["source"],
                },
            )
            st.session_state.history = st.session_state.history[:8]
            if result.get("error"):
                st.warning("Groq did not answer cleanly, so the app used the local fallback instead.")

        if st.session_state.latest_answer:
            safe_source = html.escape(st.session_state.latest_source)
            safe_answer = html.escape(st.session_state.latest_answer)
            st.markdown(
                f"""
                <div class="answer-card">
                    <div class="answer-label">Latest bad advice ({safe_source})</div>
                    <div class="answer-text">{safe_answer}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with right_col:
        st.markdown(
            """
            <div class="panel-card">
                <div class="eyebrow">Why It Pops</div>
                <div class="panel-copy">
                    Short outputs, sarcastic tone, escalating chaos, and a polished one-screen demo make this feel
                    punchy in a live presentation.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        status = get_advisor_status()
        st.markdown("### Setup")
        st.write(f"Model: `{status.model}`")
        st.write("Env var: `GROQ_API_KEY`")
        st.write("Fallback mode works even without an API key.")

        if st.button("Clear history", use_container_width=True):
            reset_chaos()
            st.rerun()


def render_history() -> None:
    st.markdown(
        """
        <div class="history-card">
            <div class="eyebrow">Recent Chaos</div>
            <div class="history-copy">
                The app keeps a short local streak so repeat questions get more dramatic.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.history:
        st.info("Ask your first question to start the chaos log.")
        return

    for item in st.session_state.history:
        with st.container(border=True):
            st.caption(item["source"])
            st.write(f"**Q:** {item['question']}")
            st.write(f"**A:** {item['answer']}")


inject_styles()
init_state()
apply_pending_question_input()
render_sidebar()
render_header()
render_controls()
st.markdown("### Chaos Log")
render_history()
