import logging
import os
import sys
from html import escape
from pathlib import Path

import httpx
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.exercises.catalog import exercise_label
from ui.landing_page import render_landing_page
from ui.live_coach import render_live_coach
from ui.theme import page_url, render_app_header


logger = logging.getLogger(__name__)
API_URL = os.getenv("LIVEFIT_API_URL", "http://127.0.0.1:8000")
PAGES = {"Home", "Dashboard", "Live Coaching", "Login", "Sign Up"}
LEGACY_DASHBOARD_PAGES = {"AI Coach", "Avatar Coach", "History", "Privacy"}
AUTH_STATE_KEYS = ("access_token", "auth_user_id", "auth_is_demo")

st.set_page_config(
    page_title="LiveFit AI",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if st.session_state.pop("reset_dashboard_widgets", False):
    for key in (
        "dashboard_coach_session",
        "dashboard_delete_session",
        "dashboard_confirm_delete",
    ):
        st.session_state.pop(key, None)


def api(method: str, path: str, **kwargs):
    headers = dict(kwargs.pop("headers", {}))
    access_token = st.session_state.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"
    if headers:
        kwargs["headers"] = headers

    try:
        response = httpx.request(method, f"{API_URL}{path}", timeout=60, **kwargs)
        response.raise_for_status()
        return response
    except httpx.HTTPStatusError as exc:
        logger.warning(
            "LiveFit API request failed with HTTP %s for %s",
            exc.response.status_code,
            path,
        )
        try:
            body = exc.response.json()
            detail = body.get("detail") if isinstance(body, dict) else None
        except ValueError:
            detail = None
        if isinstance(detail, str):
            st.error(detail)
        else:
            st.error(f"LiveFit returned an error (HTTP {exc.response.status_code}).")
        return None
    except httpx.RequestError:
        logger.exception("LiveFit API request failed for %s", path)
        st.error("LiveFit couldn't connect just now. Please try again in a moment.")
        return None


def save_auth(response: httpx.Response) -> None:
    data = response.json()
    st.session_state.access_token = data["access_token"]
    st.session_state.auth_user_id = data["user_id"]
    st.session_state.auth_is_demo = data["is_demo"]


def render_auth_page(page: str, dark_mode: bool) -> None:
    is_signup = page == "Sign Up"
    title = "Create your account" if is_signup else "Welcome back"
    description = (
        "Save your workouts and keep your coaching history together."
        if is_signup
        else "Sign in to pick up where your training left off."
    )
    st.html(
        f"""
        <section class="lf-auth-heading">
            <span>LiveFit account</span>
            <h1>{title}</h1>
            <p>{description}</p>
        </section>
        """
    )
    notice = st.session_state.pop("auth_notice", None)
    if notice:
        st.info(notice)

    with st.container(key="auth-card", border=True):
        with st.form("signup_form" if is_signup else "login_form"):
            email = st.text_input("Email address", key="auth_email", max_chars=254)
            password = st.text_input(
                "Password",
                type="password",
                key="auth_password",
                max_chars=128,
                help="Use at least 8 characters." if is_signup else None,
            )
            confirmation = ""
            if is_signup:
                confirmation = st.text_input(
                    "Confirm password",
                    type="password",
                    key="auth_password_confirmation",
                    max_chars=128,
                )
            submitted = st.form_submit_button(
                "Create account" if is_signup else "Log in",
                type="primary",
                use_container_width=True,
            )
        if submitted:
            if is_signup and len(password) < 8:
                st.error("Use a password with at least 8 characters.")
            elif is_signup and password != confirmation:
                st.error("The passwords do not match.")
            else:
                endpoint = "signup" if is_signup else "login"
                response = api(
                    "POST",
                    f"/api/v1/auth/{endpoint}",
                    json={"email": email, "password": password},
                )
                if response:
                    save_auth(response)
                    st.query_params["page"] = "Dashboard"
                    st.query_params["theme"] = "dark" if dark_mode else "light"
                    st.rerun()

    if is_signup:
        st.markdown(
            f'<p class="lf-auth-switch">Already have an account? '
            f'<a href="{escape(page_url("Login", dark_mode), quote=True)}">Log in</a></p>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<p class="lf-auth-switch">New to LiveFit? '
            f'<a href="{escape(page_url("Sign Up", dark_mode), quote=True)}">Create an account</a></p>',
            unsafe_allow_html=True,
        )

    if st.button("Try demo without an account", key="auth_try_demo"):
        response = api("POST", "/api/v1/auth/demo")
        if response:
            save_auth(response)
            st.query_params["page"] = "Dashboard"
            st.query_params["theme"] = "dark" if dark_mode else "light"
            st.rerun()


def start_demo() -> None:
    response = api("POST", "/api/v1/auth/demo")
    if response:
        save_auth(response)
        st.query_params["page"] = "Dashboard"


def navigate_to(page: str, dark_mode: bool) -> None:
    st.query_params["page"] = page
    st.query_params["theme"] = "dark" if dark_mode else "light"


page = st.query_params.get("page", "Home")
if page in LEGACY_DASHBOARD_PAGES:
    page = "Dashboard"
if page not in PAGES and page != "Logout":
    page = "Home"
dark_mode = st.query_params.get("theme", "light") == "dark"

if page == "Logout":
    if st.session_state.get("access_token"):
        api("POST", "/api/v1/auth/logout")
    for key in AUTH_STATE_KEYS:
        st.session_state.pop(key, None)
    st.query_params["page"] = "Home"
    st.query_params["theme"] = "dark" if dark_mode else "light"
    st.rerun()

if st.query_params.get("demo") == "true" and not st.session_state.get("access_token"):
    demo_response = api("POST", "/api/v1/auth/demo")
    if demo_response:
        save_auth(demo_response)
        st.query_params["page"] = "Dashboard"
        st.query_params["theme"] = "dark" if dark_mode else "light"
        if "demo" in st.query_params:
            del st.query_params["demo"]
        st.rerun()
    page = "Login"

authenticated = bool(st.session_state.get("access_token"))
if authenticated and page in {"Home", "Login", "Sign Up"}:
    page = "Dashboard"
if authenticated:
    st.session_state.pop("auth_password", None)
    st.session_state.pop("auth_password_confirmation", None)
if page in {"Dashboard", "Live Coaching"} and not authenticated:
    st.session_state.auth_notice = "Log in or try a demo to start training."
    page = "Login"

render_app_header(
    page,
    dark_mode,
    authenticated=authenticated,
    is_demo=st.session_state.get("auth_is_demo", False),
    on_demo=start_demo,
)


def render_dashboard(dark_mode: bool) -> None:
    sessions_response = api("GET", "/api/v1/sessions")
    sessions = sessions_response.json() if sessions_response else []
    session_lookup = {session["id"]: session for session in sessions}
    st.html(
        f"""
        <section class="lf-dashboard" aria-labelledby="dashboard-title">
            <header class="lf-dashboard-heading">
                <div>
                    <span class="lf-dashboard-kicker">Your training space</span>
                    <h1 id="dashboard-title">Good to see you.</h1>
                    <p>Choose how you want to train today. Your recent sessions are always close by.</p>
                </div>
                <div class="lf-dashboard-total" aria-label="{len(sessions)} sessions">
                    <span>Total sessions</span>
                    <strong>{len(sessions)}</strong>
                </div>
            </header>
        </section>
        """
    )
    st.button(
        "Start a live workout\n\nReal-time form cues and hands-free rep counting",
        key="dashboard-start-workout",
        type="primary",
        icon=":material/fitness_center:",
        on_click=navigate_to,
        args=("Live Coaching", dark_mode),
        use_container_width=True,
    )

    st.html(
        f"""
        <div class="lf-section-title">
            <h2>Recent workouts</h2>
            <span>{len(sessions)} total</span>
        </div>
        """
    )
    if sessions:
        status_labels = {
            "created": "In progress",
            "recording": "In progress",
            "ready": "Ready",
            "queued": "In progress",
            "processing": "In progress",
            "completed": "Complete",
            "failed": "Needs attention",
            "cancelled": "Stopped",
        }
        workout_rows = []
        for session in sessions[:6]:
            status = session["status"]
            status_class = "lf-status-warning" if status in {"failed", "cancelled"} else ""
            mode = "Live session" if session["mode"] == "live" else "Recorded session"
            date = str(session["created_at"]).replace("T", " ")[:16]
            workout_rows.append(
                f"""
                <div class="lf-workout-row">
                    <span class="lf-workout-icon" aria-hidden="true">REP</span>
                    <span class="lf-workout-main">
                        <strong>{escape(exercise_label(session["exercise"]))}</strong>
                        <span>{escape(mode)} · {escape(date)}</span>
                    </span>
                    <span class="lf-status-badge {status_class}">{escape(status_labels.get(status, "In progress"))}</span>
                </div>
                """
            )
        st.html(f'<div class="lf-workout-list">{"".join(workout_rows)}</div>')
    else:
        st.html(
            """
            <div class="lf-workout-list lf-empty-state">
                <strong>Your progress starts with one session.</strong>
                <span>Complete a live workout and it will show up here.</span>
            </div>
            """
        )

    with st.container(border=True):
        st.subheader("Ask your coach")
        st.caption("Get a helpful answer grounded in one of your workout summaries.")

        if not sessions:
            st.write("Finish a workout first, then your coach can answer questions about it.")
        else:
            session_ids = list(session_lookup)
            active_session = st.session_state.get("active_session_id")
            selected_index = session_ids.index(active_session) if active_session in session_lookup else 0

            selected_session_id = st.selectbox(
                "Choose a workout",
                session_ids,
                index=selected_index,
                format_func=lambda session_id: (
                    f"{exercise_label(session_lookup[session_id]['exercise'])} · "
                    f"{str(session_lookup[session_id]['created_at']).replace('T', ' ')[:16]}"
                ),
                key="dashboard_coach_session",
            )
            chat_response = api("GET", f"/api/v1/sessions/{selected_session_id}/chat")
            if chat_response:
                for message in chat_response.json():
                    with st.chat_message(message["role"]):
                        st.markdown(message["content"])

            question = st.chat_input(
                "Ask your question",
                key="dashboard_coach_input",
            )
            if question:
                response = api(
                    "POST",
                    f"/api/v1/sessions/{selected_session_id}/chat",
                    json={"message": question},
                )
                if response:
                    st.rerun()

    with st.expander("Manage workout history", expanded=False):
        if not sessions:
            st.caption("There are no workouts to remove.")
        else:
            delete_session_id = st.selectbox(
                "Workout to remove",
                list(session_lookup),
                format_func=lambda session_id: (
                    f"{exercise_label(session_lookup[session_id]['exercise'])} · "
                    f"{str(session_lookup[session_id]['created_at']).replace('T', ' ')[:16]}"
                ),
                key="dashboard_delete_session",
            )
            confirm_delete = st.checkbox(
                "Permanently remove this workout and its chat history.",
                key="dashboard_confirm_delete",
            )
            if st.button(
                "Remove workout",
                disabled=not confirm_delete,
                key="dashboard_delete_button",
            ):
                deleted = api("DELETE", f"/api/v1/sessions/{delete_session_id}")
                if deleted:
                    if st.session_state.get("active_session_id") == delete_session_id:
                        st.session_state.pop("active_session_id", None)
                    st.session_state.reset_dashboard_widgets = True
                    st.rerun()


def render_live_coaching(dark_mode: bool) -> None:
    render_live_coach(API_URL, dark_mode, st.session_state["access_token"])


if page == "Home":
    demo_url = page_url("Dashboard", dark_mode) + "&demo=true"
    render_landing_page(
        dark_mode,
        page_url("Home", dark_mode),
        demo_url,
        page_url("Sign Up", dark_mode),
    )
elif page == "Dashboard":
    render_dashboard(dark_mode)
elif page == "Live Coaching":
    render_live_coaching(dark_mode)
elif page in {"Login", "Sign Up"}:
    render_auth_page(page, dark_mode)
