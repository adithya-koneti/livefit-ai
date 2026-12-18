from collections.abc import Callable
from base64 import b64encode
from html import escape
from pathlib import Path
from urllib.parse import urlencode

import streamlit as st


_GLOBAL_STYLE = """
<style>
    @view-transition { navigation: auto; }

    ::view-transition-old(root) {
        animation: lf-view-out 130ms ease both;
    }

    ::view-transition-new(root) {
        animation: lf-view-in 240ms ease both;
    }

    @keyframes lf-view-out {
        to { opacity: 0; }
    }

    @keyframes lf-view-in {
        from { opacity: 0; }
        to { opacity: 1; }
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1500px;
        padding-top: 1.25rem;
        padding-bottom: 3rem;
        padding-left: clamp(1rem, 2.4vw, 2rem);
        padding-right: clamp(1rem, 2.4vw, 2rem);
    }

    [data-testid="stSidebar"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="stToolbar"] {
        display: none !important;
    }

    [data-testid="stHeader"] {
        height: 0 !important;
        min-height: 0 !important;
        background: transparent !important;
    }

    [data-testid="stAlert"] {
        border-color: #e5e5e5 !important;
        background: #f7f7f7 !important;
        color: #222222 !important;
    }

    [data-testid="stAlert"] svg {
        color: #555555 !important;
    }

    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stExpander"] {
        border-color: #e5e5e5 !important;
    }

    .lf-app-header {
        width: min(1500px, 100%);
        margin: 0 auto 1.5rem;
        font-family: Inter, Manrope, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }

    .lf-app-header *,
    .lf-app-header *::before,
    .lf-app-header *::after {
        box-sizing: border-box;
    }

    .lf-app-nav {
        --lf-shell-surface: #fcfdf9;
        --lf-shell-text: #173a2b;
        --lf-shell-muted: #637269;
        --lf-shell-border: #dfe7df;
        min-height: 68px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        padding: 10px 18px;
        border: 1px solid var(--lf-shell-border);
        border-radius: 12px;
        background: var(--lf-shell-surface);
        color: var(--lf-shell-text);
        box-shadow: 0 12px 30px rgba(31, 57, 39, 0.08);
        backdrop-filter: blur(16px);
    }

    .lf-app-brand {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        color: var(--lf-shell-text) !important;
        font-size: 15px;
        font-weight: 750;
        letter-spacing: -0.04em;
        text-decoration: none !important;
        white-space: nowrap;
    }

    .lf-app-brand-mark {
        width: 34px;
        height: 34px;
        display: block;
    }

    .lf-app-brand-mark img {
        display: block;
        width: 100%;
        height: 100%;
    }

    .lf-app-links {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: clamp(14px, 2vw, 26px);
    }

    .lf-app-links a,
    .lf-app-auth-link,
    .lf-theme-button,
    .lf-app-dashboard-link {
        color: var(--lf-shell-muted) !important;
        font-size: 12px;
        font-weight: 620;
        text-decoration: none !important;
        transition: color 180ms ease, background 180ms ease, border-color 180ms ease;
        white-space: nowrap;
    }

    .lf-app-links a {
        padding: 8px 10px;
        border-radius: 999px;
    }

    .lf-app-links a:hover,
    .lf-app-auth-link:hover,
    .lf-theme-button:hover {
        color: var(--lf-shell-text) !important;
    }

    .lf-app-links a[aria-current="page"] {
        background: #edf4e8;
        color: #24533a !important;
    }

    .lf-app-actions {
        display: flex;
        align-items: center;
        gap: 10px;
    }

    .lf-app-auth-link {
        min-height: 36px;
        display: inline-flex;
        align-items: center;
        padding: 0 9px;
        border-radius: 8px;
    }

    .lf-app-demo-badge {
        padding: 5px 8px;
        border: 1px solid var(--lf-shell-border);
        border-radius: 999px;
        color: var(--lf-shell-muted);
        font-size: 10px;
        font-weight: 750;
        text-transform: uppercase;
    }

    .lf-theme-button,
    .lf-app-dashboard-link {
        min-height: 38px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 0 12px;
        border: 1px solid var(--lf-shell-border);
        border-radius: 8px;
    }

    .lf-theme-form {
        margin: 0;
    }

    .lf-theme-button {
        background: transparent;
        color: var(--lf-shell-muted);
        cursor: pointer;
        font: inherit;
        font-size: 12px;
        font-weight: 620;
    }

    .lf-theme-toggle-track {
        width: 32px;
        height: 18px;
        display: inline-flex;
        align-items: center;
        padding: 2px;
        border-radius: 999px;
        background: #dfe7df;
        transition: background 220ms ease;
    }

    .lf-theme-toggle-knob {
        width: 14px;
        height: 14px;
        border-radius: 50%;
        background: #ffffff;
        box-shadow: 0 1px 3px rgba(0, 0, 0, .2);
        transition: transform 220ms cubic-bezier(.2, .8, .2, 1);
    }

    .lf-theme-button[aria-pressed="true"] .lf-theme-toggle-track {
        background: #3f7652;
    }

    .lf-theme-button[aria-pressed="true"] .lf-theme-toggle-knob {
        transform: translateX(14px);
    }

    .lf-theme-button:active .lf-theme-toggle-knob {
        transform: scale(.88);
    }

    .lf-app-dashboard-link {
        border-color: #173a2b;
        background: #173a2b;
        color: #ffffff !important;
    }

    .lf-app-dashboard-link:hover {
        background: #24533a;
    }

    .lf-auth-heading {
        max-width: 600px;
        margin: 36px auto 20px;
        text-align: center;
    }

    .lf-auth-heading span {
        color: #3f7652;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: .13em;
        text-transform: uppercase;
    }

    .lf-auth-heading h1 {
        margin: 8px 0;
        color: #1c2e22;
        font-size: clamp(30px, 4vw, 42px);
        letter-spacing: -.05em;
    }

    .lf-auth-heading p {
        margin: 0;
        color: #68756b;
        font-size: 13px;
    }

    .st-key-auth-card {
        max-width: 520px;
        margin: 0 auto;
    }

    .lf-auth-switch {
        margin: 14px 0 32px;
        color: #68756b;
        font-size: 12px;
        text-align: center;
    }

    .lf-auth-switch a {
        color: #24533a;
        font-weight: 700;
        text-decoration: underline;
        text-underline-offset: 3px;
    }

    .lf-app-dashboard-link svg {
        width: 16px;
        height: 16px;
        fill: none;
        stroke: currentColor;
        stroke-linecap: round;
        stroke-linejoin: round;
        stroke-width: 1.8;
    }

    .lf-app-header :is(a, button):focus-visible {
        outline: 3px solid #888;
        outline-offset: 3px;
        border-radius: 5px;
    }

    @media (max-width: 760px) {
        .lf-app-header {
            margin-bottom: 1rem;
        }

        .lf-app-nav {
            min-height: 60px;
            flex-wrap: wrap;
            gap: 10px;
            padding: 8px 10px;
        }

        .lf-app-links {
            order: 3;
            flex: 0 0 100%;
            display: flex;
            justify-content: flex-start;
            gap: 18px;
            overflow-x: auto;
            padding: 8px 2px 2px;
            border-top: 1px solid var(--lf-shell-border);
            scrollbar-width: none;
        }

        .lf-app-links::-webkit-scrollbar { display: none; }

        .lf-app-actions {
            flex-wrap: wrap;
            justify-content: flex-end;
            gap: 6px;
        }

        .lf-theme-button,
        .lf-app-auth-link,
        .lf-app-dashboard-link {
            min-height: 34px;
            padding: 0 8px;
            font-size: 10px;
        }

        .lf-app-demo-badge { display: none; }

        .lf-app-brand {
            font-size: 13px;
        }

        .lf-app-brand-mark {
            width: 31px;
            height: 31px;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .lf-app-header *,
        .lf-app-header *::before,
        .lf-app-header *::after {
            scroll-behavior: auto !important;
            transition-duration: 0.01ms !important;
        }

        ::view-transition-old(root),
        ::view-transition-new(root) {
            animation-duration: 0.01ms !important;
        }
    }
</style>
"""

_DARK_STYLE = """
<style>
    :root {
        color-scheme: light;
    }

    :root:has(.lf-app-nav[data-theme="dark"]) {
        color-scheme: dark;
    }

    body:has(.lf-app-nav[data-theme="dark"]) {
        background-color: #111111 !important;
        color: #f2f2f2 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        [data-testid="stApp"],
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"]
    ) {
        background-color: #111111 !important;
        color: #f2f2f2 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        [data-testid="stHeader"],
        [data-testid="stToolbar"]
    ) {
        background-color: #111111 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) [data-testid="stSidebar"] {
        background-color: #171717 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        [data-testid="stMarkdownContainer"],
        [data-testid="stMarkdownContainer"] :is(h1, h2, h3, h4, p, li, strong),
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        label,
        .stCaption
    ) {
        color: #eeeeee !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea,
        [data-testid="stNumberInput"] input,
        [data-testid="stDateInput"] input,
        [data-baseweb="select"] > div,
        [data-testid="stFileUploaderDropzone"],
        [data-testid="stChatInput"] textarea
    ) {
        border-color: #444444 !important;
        background: #1b1b1b !important;
        color: #f2f2f2 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        [data-testid="stFileUploaderDropzone"] button,
        [data-testid="stButton"] button
    ) {
        border-color: #555555 !important;
        background: #202020 !important;
        color: #f2f2f2 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        [data-testid="stButton"] button:hover,
        [data-testid="stFileUploaderDropzone"] button:hover
    ) {
        border-color: #888888 !important;
        background: #303030 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        [data-testid="stAlert"],
        [data-testid="stExpander"],
        [data-testid="stChatMessage"],
        [data-testid="stMetric"],
        [data-testid="stVerticalBlockBorderWrapper"]
    ) {
        border-color: #383838 !important;
        background: #191919 !important;
        color: #eeeeee !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) [data-testid="stAlert"] svg {
        color: #cccccc !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        [data-testid="stDataFrame"],
        [data-testid="stTable"]
    ) {
        background: #171717 !important;
        color: #eeeeee !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) [data-testid="stTable"] :is(
        table,
        thead,
        tbody,
        tr,
        th,
        td
    ) {
        border-color: #383838 !important;
        background: #191919 !important;
        color: #eeeeee !important;
    }

    .lf-app-nav[data-theme="dark"] {
        --lf-shell-surface: #17231b;
        --lf-shell-text: #f2f7f1;
        --lf-shell-muted: #b7c5b9;
        --lf-shell-border: #334439;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.24);
    }

    .lf-app-nav[data-theme="dark"] .lf-app-links a[aria-current="page"] {
        background: #263a2b;
        color: #d8f6a7 !important;
    }

    .lf-app-nav[data-theme="dark"] .lf-app-dashboard-link {
        border-color: #c9ef9c;
        background: #c9ef9c;
        color: #183323 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) .lf-auth-heading h1 {
        color: #edf4ed;
    }

    body:has(.lf-app-nav[data-theme="dark"]) .lf-auth-heading p,
    body:has(.lf-app-nav[data-theme="dark"]) .lf-auth-switch {
        color: #b4c1b6;
    }

    body:has(.lf-app-nav[data-theme="dark"]) .lf-auth-switch a {
        color: #c9ef9c;
    }

    .lf-app-nav[data-theme="dark"] .lf-theme-toggle-track {
        background: #65996b;
    }
</style>
"""

_APP_STYLE = """
<style>
    body:has(.lf-app-nav[data-theme="light"]) {
        background: #f5f7f2 !important;
        color: #1c2e22 !important;
    }

    body:has(.lf-app-nav[data-theme="light"]) :is(
        [data-testid="stApp"],
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"]
    ) {
        background: #f5f7f2 !important;
        color: #1c2e22 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) {
        background: #111a14 !important;
        color: #edf4ed !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        [data-testid="stApp"],
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"]
    ) {
        background: #111a14 !important;
        color: #edf4ed !important;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1500px;
        padding-top: 0.7rem;
        padding-bottom: 4rem;
    }

    body:has(.lf-app-nav[data-theme="light"]) [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #e1e9e0 !important;
        border-radius: 18px !important;
        background: #fcfdf9 !important;
        box-shadow: 0 12px 28px rgba(31, 57, 39, 0.06);
    }

    body:has(.lf-app-nav[data-theme="dark"]) [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #334439 !important;
        border-radius: 18px !important;
        background: #19251d !important;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.16);
    }

    [data-testid="stButton"] button {
        min-height: 42px;
        border-radius: 999px !important;
        font-weight: 650;
        transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease;
    }

    .st-key-dashboard-start-workout [data-testid="stButton"] button {
        min-height: 112px;
        justify-content: flex-start;
        padding: 22px 28px;
        border-radius: 20px !important;
        text-align: left;
        white-space: pre-line;
        font-size: 16px;
    }

    [data-testid="stButton"] button:hover:not(:disabled) {
        transform: translateY(-1px);
        box-shadow: 0 8px 18px rgba(31, 57, 39, 0.12);
    }

    body:has(.lf-app-nav[data-theme="light"]) [data-testid="stButton"] button[kind="primary"] {
        border-color: #173a2b !important;
        background: #173a2b !important;
        color: #ffffff !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) [data-testid="stButton"] button[kind="primary"] {
        border-color: #c9ef9c !important;
        background: #c9ef9c !important;
        color: #183323 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) .st-key-dashboard-start-workout [data-testid="stButton"] button {
        border-color: #c9ef9c !important;
        background-color: #c9ef9c !important;
        color: #183323 !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) .st-key-dashboard-start-workout [data-testid="stButton"] button * {
        color: #183323 !important;
    }

    body:has(.lf-app-nav[data-theme="light"]) :is(
        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea,
        [data-testid="stNumberInput"] input,
        [data-baseweb="select"] > div,
        [data-testid="stFileUploaderDropzone"],
        [data-testid="stChatInput"] textarea
    ) {
        border-color: #dfe7df !important;
        border-radius: 12px !important;
        background: #ffffff !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        [data-testid="stExpander"],
        [data-testid="stChatMessage"],
        [data-testid="stMetric"]
    ) {
        border-color: #334439 !important;
        border-radius: 16px !important;
        background: #19251d !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) [data-testid="stChatInput"] textarea {
        color: #f2f7f1 !important;
        font-size: 14px !important;
    }

    body:has(.lf-app-nav[data-theme="dark"]) [data-testid="stChatInput"] textarea::placeholder {
        color: #b7c5b9 !important;
        opacity: 1;
    }

    .lf-dashboard { color: #1c2e22; }

    .lf-dashboard-heading {
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 24px;
        margin: 0 0 26px;
    }

    .lf-dashboard-kicker {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        color: #3f7652;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: .13em;
        text-transform: uppercase;
    }

    .lf-dashboard-kicker::before {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #91c869;
        content: "";
    }

    .lf-dashboard-heading h1 {
        margin: 8px 0 7px;
        color: #1c2e22;
        font-size: clamp(32px, 4vw, 46px);
        font-weight: 760;
        letter-spacing: -.055em;
        line-height: 1.08;
    }

    .lf-dashboard-heading p {
        margin: 0;
        color: #68756b;
        font-size: 14px;
        line-height: 1.6;
    }

    .lf-dashboard-total {
        min-width: 132px;
        padding: 14px 18px;
        border: 1px solid #dfe7df;
        border-radius: 16px;
        background: #fcfdf9;
        text-align: right;
    }

    .lf-dashboard-total span,
    .lf-dashboard-total strong { display: block; }

    .lf-dashboard-total span {
        color: #68756b;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: .08em;
        text-transform: uppercase;
    }

    .lf-dashboard-total strong {
        margin-top: 2px;
        color: #1c2e22;
        font-size: 28px;
        letter-spacing: -.05em;
    }

    .lf-action-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 16px;
        margin-bottom: 36px;
    }

    .lf-action-grid-single {
        grid-template-columns: minmax(0, 1fr);
    }

    .lf-action-grid-single .lf-action-card {
        min-height: 150px;
        flex-direction: row;
        align-items: center;
        gap: 20px;
        padding: 24px 30px;
    }

    .lf-action-grid-single .lf-action-icon {
        flex: 0 0 42px;
        margin-bottom: 0;
    }

    .lf-action-grid-single .lf-action-card strong {
        flex: 0 0 180px;
    }

    .lf-action-grid-single .lf-action-card > span:not(.lf-action-icon):not(.lf-action-link) {
        flex: 1;
        margin: 0;
    }

    .lf-action-grid-single .lf-action-link {
        flex: 0 0 auto;
        margin: 0;
    }

    .lf-action-card {
        position: relative;
        display: flex;
        min-height: 206px;
        flex-direction: column;
        align-items: flex-start;
        overflow: hidden;
        padding: 24px;
        border: 1px solid #dfe7df;
        border-radius: 20px;
        background: #fcfdf9;
        color: #1c2e22 !important;
        text-decoration: none !important;
        box-shadow: 0 10px 24px rgba(31, 57, 39, 0.05);
        transition: transform 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
    }

    .lf-action-card::after {
        position: absolute;
        right: -44px;
        bottom: -96px;
        width: 190px;
        height: 190px;
        border: 1px solid rgba(41, 91, 61, .10);
        border-radius: 50%;
        content: "";
        box-shadow: 0 0 0 24px rgba(41, 91, 61, .035), 0 0 0 48px rgba(41, 91, 61, .025);
        pointer-events: none;
    }

    .lf-action-card:hover {
        transform: translateY(-3px);
        border-color: #b8cdb8;
        box-shadow: 0 18px 34px rgba(31, 57, 39, 0.11);
    }

    .lf-action-card.lf-action-primary {
        border-color: #173a2b;
        background: linear-gradient(135deg, #173a2b, #24533a);
        color: #ffffff !important;
    }

    .lf-action-primary::after {
        border-color: rgba(215, 246, 167, .22);
        box-shadow: 0 0 0 24px rgba(215, 246, 167, .08), 0 0 0 48px rgba(215, 246, 167, .04);
    }

    .lf-action-icon {
        display: grid;
        width: 42px;
        height: 42px;
        place-items: center;
        margin-bottom: 18px;
        border: 1px solid #dfe7df;
        border-radius: 13px;
        background: #f1f5ee;
        color: #24533a;
        font-size: 8px;
        font-weight: 900;
        letter-spacing: .06em;
    }

    .lf-action-primary .lf-action-icon {
        border-color: rgba(255,255,255,.2);
        background: rgba(255,255,255,.1);
        color: #d8f6a7;
    }

    .lf-action-card strong {
        font-size: 19px;
        font-weight: 730;
        letter-spacing: -.035em;
    }

    .lf-action-card > span:not(.lf-action-icon) {
        margin-top: 6px;
        color: #68756b;
        font-size: 12px;
        line-height: 1.55;
    }

    .lf-action-primary > span:not(.lf-action-icon) { color: #d4dfd4; }

    .lf-action-link {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        margin-top: 16px;
        color: #24533a;
        font-size: 11px;
        font-weight: 750;
        letter-spacing: .025em;
    }

    .lf-action-primary .lf-action-link { color: #d8f6a7; }

    .lf-action-link svg { width: 15px; height: 15px; }

    .lf-section-title {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 16px;
        margin: 0 0 14px;
    }

    .lf-section-title h2 {
        margin: 0;
        color: #1c2e22;
        font-size: 21px;
        font-weight: 730;
        letter-spacing: -.04em;
    }

    .lf-section-title span {
        color: #68756b;
        font-size: 11px;
    }

    .lf-workout-list {
        overflow: hidden;
        margin-bottom: 30px;
        border: 1px solid #dfe7df;
        border-radius: 18px;
        background: #fcfdf9;
    }

    .lf-workout-row {
        display: grid;
        grid-template-columns: 42px minmax(0, 1fr) auto;
        align-items: center;
        gap: 14px;
        min-height: 72px;
        padding: 12px 18px;
        border-bottom: 1px solid #edf1ec;
    }

    .lf-workout-row:last-child { border-bottom: 0; }

    .lf-workout-icon {
        display: grid;
        width: 40px;
        height: 40px;
        place-items: center;
        border-radius: 13px;
        background: #edf4e8;
        color: #2f6846;
        font-size: 8px;
        font-weight: 900;
        letter-spacing: .04em;
    }

    .lf-workout-main strong {
        display: block;
        color: #1c2e22;
        font-size: 13px;
        font-weight: 700;
    }

    .lf-workout-main span {
        display: block;
        margin-top: 3px;
        color: #718076;
        font-size: 10px;
    }

    .lf-status-badge {
        padding: 6px 10px;
        border-radius: 999px;
        background: #edf4e8;
        color: #2f6846;
        font-size: 10px;
        font-weight: 700;
        white-space: nowrap;
    }

    .lf-status-badge.lf-status-warning {
        background: #fff3dc;
        color: #8c5b12;
    }

    .lf-empty-state {
        display: grid;
        justify-items: center;
        gap: 9px;
        padding: 30px 18px;
        color: #68756b;
        text-align: center;
    }

    .lf-empty-state strong { color: #1c2e22; font-size: 14px; }
    .lf-empty-state span { font-size: 11px; }

    .lf-app-header :is(a, button):focus-visible,
    .lf-action-card:focus-visible {
        outline: 3px solid #8ccf6b;
        outline-offset: 4px;
    }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        .lf-dashboard-heading h1,
        .lf-dashboard-total strong,
        .lf-section-title h2,
        .lf-workout-main strong,
        .lf-empty-state strong
    ) { color: #edf4ed; }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        .lf-dashboard-heading p,
        .lf-dashboard-total span,
        .lf-section-title span,
        .lf-workout-main span
    ) { color: #b4c1b6; }

    body:has(.lf-app-nav[data-theme="dark"]) :is(
        .lf-dashboard-total,
        .lf-action-card:not(.lf-action-primary),
        .lf-workout-list
    ) {
        border-color: #334439;
        background: #19251d;
    }

    body:has(.lf-app-nav[data-theme="dark"]) .lf-action-card:not(.lf-action-primary) { color: #edf4ed !important; }
    body:has(.lf-app-nav[data-theme="dark"]) .lf-action-card:not(.lf-action-primary) > span:not(.lf-action-icon) { color: #b4c1b6; }
    body:has(.lf-app-nav[data-theme="dark"]) .lf-workout-row { border-color: #2b3a2f; }
    body:has(.lf-app-nav[data-theme="dark"]) .lf-workout-icon,
    body:has(.lf-app-nav[data-theme="dark"]) .lf-action-icon { background: #263a2b; color: #c9ef9c; }
    body:has(.lf-app-nav[data-theme="dark"]) .lf-action-card:not(.lf-action-primary) .lf-action-link { color: #c9ef9c; }
    body:has(.lf-app-nav[data-theme="dark"]) .lf-action-card:not(.lf-action-primary)::after { border-color: rgba(201,239,156,.12); }
    body:has(.lf-app-nav[data-theme="dark"]) .lf-empty-state { color: #b4c1b6; }
    @media (max-width: 720px) {
        .lf-dashboard-heading { align-items: flex-start; }
        .lf-dashboard-total { min-width: 96px; padding: 11px 12px; }
        .lf-action-grid { grid-template-columns: 1fr; }
        .lf-action-card { min-height: 180px; }
        .lf-action-grid-single .lf-action-card { flex-wrap: wrap; gap: 12px; }
        .lf-action-grid-single .lf-action-card strong { flex: 1; }
        .lf-action-grid-single .lf-action-card > span:not(.lf-action-icon):not(.lf-action-link) { flex: 0 0 100%; }
        .lf-action-grid-single .lf-action-link { margin-left: 54px; }
    }

    @media (prefers-reduced-motion: reduce) {
        .lf-app-header *,
        .lf-action-card,
        [data-testid="stButton"] button {
            scroll-behavior: auto !important;
            animation-duration: 0.01ms !important;
            transition-duration: 0.01ms !important;
        }
    }
</style>
"""


def page_url(page: str, dark_mode: bool) -> str:
    return "?" + urlencode({"page": page, "theme": "dark" if dark_mode else "light"})


def svg_data_uri(filename: str) -> str:
    path = Path(__file__).resolve().parent / "static" / filename
    encoded = b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def _set_page(page: str, dark_mode: bool) -> None:
    st.query_params["page"] = page
    st.query_params["theme"] = "dark" if dark_mode else "light"


def _set_theme(dark_mode: bool) -> None:
    st.query_params["theme"] = "light" if dark_mode else "dark"


def render_app_header(
    page: str,
    dark_mode: bool,
    authenticated: bool = False,
    is_demo: bool = False,
    on_demo: Callable[[], None] | None = None,
) -> None:
    logo_src = escape(svg_data_uri("livefit-mark.svg"), quote=True)
    theme_label = "Light mode" if dark_mode else "Dark mode"
    style = f"""
    <style>
        .st-key-lf-app-header {{
            width: min(1500px, 100%);
            margin: 0 auto 1.5rem;
            padding: 8px 12px;
            border: 1px solid #dfe7df;
            border-radius: 14px;
            background: #fcfdf9;
            box-shadow: 0 12px 30px rgba(31, 57, 39, 0.08);
        }}
        body:has(.lf-app-nav[data-theme="dark"]) .st-key-lf-app-header {{
            border-color: #334439;
            background: #19251d;
        }}
        .st-key-lf-app-header [data-testid="stButton"] button {{
            min-height: 38px;
            padding: 0 10px;
            border: 1px solid transparent;
            border-radius: 999px;
            color: #637269;
            font-size: 12px;
            font-weight: 650;
            white-space: nowrap;
        }}
        .st-key-lf-brand-home [data-testid="stButton"] button {{
            position: relative;
            display: flex;
            align-items: center;
            justify-content: flex-start;
            padding-left: 46px;
            color: #173a2b;
            font-size: 15px;
            font-weight: 750;
            text-align: left;
        }}
        .st-key-lf-brand-home [data-testid="stButton"] button::before {{
            position: absolute;
            top: 50%;
            left: 10px;
            width: 28px;
            height: 28px;
            transform: translateY(-50%);
            background: url("{logo_src}") center / contain no-repeat;
            content: "";
        }}
        body:has(.lf-app-nav[data-theme="dark"]) .st-key-lf-brand-home button {{
            color: #edf4ed;
        }}
        .st-key-lf-theme-toggle [data-testid="stButton"] button,
        .st-key-lf-account-action [data-testid="stButton"] button {{
            border-color: #dfe7df;
        }}
        body:has(.lf-app-nav[data-theme="dark"]) .st-key-lf-theme-toggle button,
        body:has(.lf-app-nav[data-theme="dark"]) .st-key-lf-account-action button {{
            border-color: #334439;
            color: #d5e0d6;
        }}
        .st-key-lf-nav-home [data-testid="stButton"] button,
        .st-key-lf-nav-dashboard [data-testid="stButton"] button,
        .st-key-lf-nav-live-coaching [data-testid="stButton"] button {{
            width: 100%;
        }}
        .st-key-lf-nav-{page.lower().replace(" ", "-")} [data-testid="stButton"] button {{
            background: #edf4e8;
            color: #24533a;
        }}
        body:has(.lf-app-nav[data-theme="dark"]) .st-key-lf-nav-{page.lower().replace(" ", "-")} button {{
            background: #263a2b;
            color: #d8f6a7;
        }}
        .st-key-lf-app-header .lf-demo-badge {{
            padding-top: 10px;
            color: #637269;
            font-size: 10px;
            font-weight: 750;
            text-align: center;
            text-transform: uppercase;
        }}
        @media (max-width: 760px) {{
            .st-key-lf-app-header {{ padding: 8px; }}
        }}
    </style>
    <div class="lf-app-nav" data-theme="{'dark' if dark_mode else 'light'}" style="display:none"></div>
    """
    st.html(_GLOBAL_STYLE + _DARK_STYLE + _APP_STYLE + style)

    with st.container(key="lf-app-header"):
        brand_col, nav_col, action_col = st.columns([2, 4, 6], vertical_alignment="center")
        with brand_col:
            st.button(
                "LiveFit AI",
                key="lf-brand-home",
                type="tertiary",
                on_click=_set_page,
                args=("Home", dark_mode),
                use_container_width=True,
            )

        with nav_col:
            if page == "Home":
                st.html(
                    """
                    <nav class="lf-app-links" aria-label="Main navigation">
                        <a href="#features">Features</a>
                        <a href="#how-it-works">How It Works</a>
                        <a href="#technology">Live preview</a>
                        <a href="#about">About</a>
                    </nav>
                    """
                )
            else:
                nav_columns = st.columns(3, gap="small")
                for column, (label, target, key) in zip(
                    nav_columns,
                    (
                        ("Home", "Home", "home"),
                        ("Dashboard", "Dashboard", "dashboard"),
                        ("Live coaching", "Live Coaching", "live-coaching"),
                    ),
                ):
                    with column:
                        st.button(
                            label,
                            key=f"lf-nav-{key}",
                            type="tertiary",
                            on_click=_set_page,
                            args=(target, dark_mode),
                            use_container_width=True,
                        )

        with action_col:
            action_columns = st.columns(4 if authenticated and is_demo else 3 if authenticated else 4, gap="small")
            if authenticated and is_demo:
                with action_columns[0]:
                    st.markdown('<div class="lf-demo-badge">Demo</div>', unsafe_allow_html=True)
                theme_column, signout_column, page_column = action_columns[1:]
            elif authenticated:
                theme_column, signout_column, page_column = action_columns
            else:
                theme_column, login_column, signup_column, demo_column = action_columns

            with theme_column:
                st.button(
                    theme_label,
                    key="lf-theme-toggle",
                    type="tertiary",
                    help="Switch the page color theme",
                    on_click=_set_theme,
                    args=(dark_mode,),
                    use_container_width=True,
                )

            if authenticated:
                with signout_column:
                    st.button(
                        "Sign out",
                        key="lf-account-action",
                        type="tertiary",
                        on_click=_set_page,
                        args=("Logout", dark_mode),
                        use_container_width=True,
                    )
                with page_column:
                    target = "Live Coaching" if page == "Dashboard" else "Dashboard"
                    label = "Start workout" if page == "Dashboard" else "Dashboard"
                    st.button(
                        label,
                        key="lf-dashboard-action",
                        type="primary",
                        on_click=_set_page,
                        args=(target, dark_mode),
                        use_container_width=True,
                    )
            else:
                with login_column:
                    st.button(
                        "Log in",
                        key="lf-login-action",
                        type="tertiary",
                        on_click=_set_page,
                        args=("Login", dark_mode),
                        use_container_width=True,
                    )
                with signup_column:
                    st.button(
                        "Sign up",
                        key="lf-signup-action",
                        type="tertiary",
                        on_click=_set_page,
                        args=("Sign Up", dark_mode),
                        use_container_width=True,
                    )
                with demo_column:
                    st.button(
                        "Try demo",
                        key="lf-demo-action",
                        type="primary",
                        on_click=on_demo,
                        help="Start a demo workout session without an account",
                        use_container_width=True,
                    )
