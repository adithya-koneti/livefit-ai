from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

from ui.theme import svg_data_uri


_LANDING_PAGE = r"""
<style>
    :root {
        --lf-navy: #17291f;
        --lf-blue: #245b3d;
        --lf-electric: #9bd273;
        --lf-ink: #1b2b21;
        --lf-muted: #66736a;
        --lf-line: #dfe7df;
        --lf-soft: #f1f5ee;
    }

    .lf-page {
        width: min(1440px, 100%);
        margin: 0 auto;
        color: var(--lf-ink);
        font-family: Inter, Manrope, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        line-height: 1.6;
    }

    .lf-page *,
    .lf-page *::before,
    .lf-page *::after {
        box-sizing: border-box;
    }

    .lf-page a {
        color: inherit;
        text-decoration: none;
    }

    .lf-page a:focus-visible,
    .lf-page summary:focus-visible {
        outline: 3px solid #777777;
        outline-offset: 4px;
        border-radius: 4px;
    }

    .lf-icons {
        position: absolute;
        width: 0;
        height: 0;
        overflow: hidden;
    }

    .lf-icon {
        width: 22px;
        height: 22px;
        flex: 0 0 auto;
        fill: none;
        stroke: currentColor;
        stroke-linecap: round;
        stroke-linejoin: round;
        stroke-width: 1.7;
    }

    .lf-brand {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        color: var(--lf-navy);
        font-size: 17px;
        font-weight: 750;
        letter-spacing: -0.045em;
        white-space: nowrap;
    }

    .lf-brand-mark {
        width: 34px;
        height: 34px;
        display: grid;
        place-items: center;
        border-radius: 10px;
        overflow: hidden;
    }

    .lf-brand-mark img {
        display: block;
        width: 100%;
        height: 100%;
    }

    .lf-button {
        min-height: 42px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 9px;
        padding: 0 17px;
        border: 1px solid transparent;
        border-radius: 12px;
        background: var(--lf-blue);
        box-shadow: 0 8px 18px rgba(29, 75, 46, 0.18);
        color: #fff !important;
        font-size: 13px;
        font-weight: 650;
        white-space: nowrap;
        transition: background 160ms ease, box-shadow 160ms ease, transform 160ms ease;
    }

    .lf-button:hover {
        background: #34734e;
        box-shadow: 0 10px 24px rgba(29, 75, 46, 0.22);
        transform: translateY(-1px);
    }

    .lf-button .lf-icon {
        width: 17px;
        height: 17px;
    }

    .lf-hero {
        display: grid;
        grid-template-columns: minmax(0, 0.94fr) minmax(0, 1.06fr);
        align-items: center;
        gap: clamp(40px, 6vw, 76px);
        padding: 78px 0 70px;
    }

    .lf-hero-copy {
        animation: lf-rise 500ms ease both;
    }

    .lf-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 9px;
        color: var(--lf-blue);
        font-size: 11px;
        font-weight: 750;
        letter-spacing: 0.105em;
        text-transform: uppercase;
    }

    .lf-eyebrow::before {
        width: 22px;
        height: 1px;
        content: "";
        background: var(--lf-blue);
    }

    .lf-hero h1 {
        margin: 19px 0 18px;
        color: var(--lf-navy);
        font-size: clamp(42px, 5.3vw, 68px);
        font-weight: 760;
        letter-spacing: -0.065em;
        line-height: 1.045;
    }

    .lf-hero h1 span {
        color: var(--lf-blue);
    }

    .lf-lead {
        max-width: 510px;
        margin: 0;
        color: var(--lf-muted);
        font-size: 16px;
        line-height: 1.75;
    }

    .lf-hero-actions {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 12px;
        margin-top: 27px;
    }

    .lf-button-secondary {
        min-height: 42px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 0 16px;
        border: 1px solid #dfe7df;
        border-radius: 9px;
        background: #fcfdf9;
        color: var(--lf-navy) !important;
        font-size: 13px;
        font-weight: 650;
        transition: border-color 160ms ease, background 160ms ease;
    }

    .lf-button-secondary:hover {
        border-color: #afc4ae;
        background: #f1f5ee;
    }

    .lf-capabilities {
        display: flex;
        flex-wrap: wrap;
        gap: 11px 20px;
        margin-top: 33px;
        color: #4f4f4f;
        font-size: 11px;
        font-weight: 580;
    }

    .lf-capabilities span {
        display: inline-flex;
        align-items: center;
        gap: 7px;
    }

    .lf-capabilities .lf-icon {
        width: 16px;
        height: 16px;
        color: var(--lf-blue);
    }

    .lf-preview-wrap {
        position: relative;
        min-width: 0;
        animation: lf-rise 620ms 80ms ease both;
    }

    .lf-preview-glow {
        position: absolute;
        inset: 9% 6%;
        border-radius: 50%;
        background: rgba(92, 142, 83, 0.16);
        filter: blur(48px);
        pointer-events: none;
    }

    .lf-product-window {
        position: relative;
        overflow: hidden;
        border: 1px solid #dfe7df;
        border-radius: 20px;
        background: #fcfdf9;
        box-shadow: 0 28px 80px rgba(31, 57, 39, 0.14), 0 3px 10px rgba(31, 57, 39, 0.04);
    }

    .lf-window-top {
        height: 48px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 0 16px;
        border-bottom: 1px solid #ededed;
        color: #333333;
        font-size: 11px;
        font-weight: 650;
    }

    .lf-window-title {
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .lf-window-title .lf-icon {
        width: 16px;
        height: 16px;
        color: var(--lf-blue);
    }

    .lf-demo-tag {
        padding: 4px 7px;
        border-radius: 5px;
        background: #f0f0f0;
        color: #222222;
        font-size: 8px;
        font-weight: 750;
        letter-spacing: 0.07em;
    }

    .lf-preview-content {
        display: grid;
        grid-template-columns: minmax(0, 1fr) 154px;
        gap: 12px;
        padding: 14px;
    }

    .lf-athlete-scene {
        position: relative;
        min-height: 290px;
        overflow: hidden;
        border-radius: 10px;
        background: radial-gradient(ellipse at 70% 8%, #34553c 0, #21382b 38%, #14251c 100%);
    }

    .lf-scene-grid {
        position: absolute;
        inset: 0;
        opacity: 0.2;
        background-image: linear-gradient(rgba(255, 255, 255, 0.12) 1px, transparent 1px), linear-gradient(90deg, rgba(255, 255, 255, 0.12) 1px, transparent 1px);
        background-size: 34px 34px;
        mask-image: linear-gradient(to bottom, #000, transparent);
    }

    .lf-scene-label {
        position: absolute;
        top: 12px;
        left: 12px;
        z-index: 2;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 8px;
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 6px;
        background: rgba(13, 30, 20, 0.72);
        color: #eeeeee;
        font-size: 9px;
        font-weight: 600;
    }

    .lf-scene-label::before {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        content: "";
        background: #9bd273;
    }

    .lf-pose {
        position: absolute;
        inset: 6% 17% 0;
        width: 66%;
        height: 94%;
        border-radius: 9px;
        object-fit: cover;
        object-position: center 38%;
    }

    .lf-angle {
        position: absolute;
        z-index: 2;
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 5px 7px;
        border: 1px solid rgba(255, 255, 255, 0.28);
        border-radius: 6px;
        background: rgba(13, 30, 20, 0.82);
        color: #eeeeee;
        font-size: 9px;
        font-weight: 620;
    }

    .lf-angle strong {
        color: #ffffff;
        font-size: 10px;
    }

    .lf-angle-knee {
        right: 8%;
        bottom: 23%;
    }

    .lf-angle-hip {
        top: 45%;
        left: 8%;
    }

    .lf-scene-foot {
        position: absolute;
        right: 10px;
        bottom: 9px;
        color: rgba(255, 255, 255, 0.58);
        font-size: 8px;
    }

    .lf-scene-foot a {
        color: inherit;
        text-decoration: underline;
        text-underline-offset: 2px;
    }

    .lf-preview-side {
        display: flex;
        flex-direction: column;
        gap: 10px;
    }

    .lf-stat-card {
        padding: 12px 11px;
        border: 1px solid #e5ece3;
        border-radius: 9px;
        background: #fcfdf9;
    }

    .lf-stat-label {
        display: block;
        margin-bottom: 5px;
        color: #666666;
        font-size: 9px;
        font-weight: 570;
    }

    .lf-stat-value {
        color: var(--lf-navy);
        font-size: 19px;
        font-weight: 750;
        letter-spacing: -0.04em;
        line-height: 1.1;
    }

    .lf-stat-value small {
        color: #888888;
        font-size: 9px;
        font-weight: 550;
        letter-spacing: 0;
    }

    .lf-status-good {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        color: #34734e;
        font-size: 11px;
        font-weight: 700;
    }

    .lf-status-good::before {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        content: "";
        background: #555555;
    }

    .lf-feedback {
        flex: 1;
        padding: 12px 11px;
        border: 1px solid #dfe7df;
        border-radius: 9px;
        background: #f1f5ee;
    }

    .lf-feedback-title {
        display: flex;
        align-items: center;
        gap: 6px;
        margin-bottom: 6px;
        color: #222222;
        font-size: 9px;
        font-weight: 700;
    }

    .lf-feedback-title .lf-icon {
        width: 14px;
        height: 14px;
    }

    .lf-feedback p {
        margin: 0;
        color: #4f4f4f;
        font-size: 9px;
        line-height: 1.55;
    }

    .lf-demo-disclaimer {
        margin: 0;
        padding: 0 15px 13px;
        color: #888888;
        font-size: 9px;
        text-align: right;
    }

    .lf-tech-strip {
        display: grid;
        grid-template-columns: 1fr auto;
        align-items: center;
        gap: 24px;
        padding: 23px 26px;
        border: 1px solid #dfe7df;
        border-radius: 13px;
        background: #f8faf6;
    }

    .lf-tech-strip p {
        margin: 0;
        color: #4f4f4f;
        font-size: 12px;
        font-weight: 650;
    }

    .lf-tech-list {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: flex-end;
        gap: 8px;
    }

    .lf-tech-list span {
        padding: 6px 10px;
        border: 1px solid #e7e7e7;
        border-radius: 6px;
        background: #fff;
        color: #4f4f4f;
        font-size: 10px;
        font-weight: 620;
    }

    .lf-section {
        padding: 92px 0;
        scroll-margin-top: 92px;
    }

    .lf-section-soft {
        margin: 0 -1.5rem;
        padding-right: 1.5rem;
        padding-left: 1.5rem;
        background: var(--lf-soft);
    }

    .lf-section-inner {
        width: min(1440px, 100%);
        margin: 0 auto;
    }

    .lf-section-heading {
        max-width: 660px;
        margin: 0 auto 38px;
        text-align: center;
    }

    .lf-section-heading .lf-eyebrow {
        justify-content: center;
    }

    .lf-section-heading .lf-eyebrow::after {
        width: 22px;
        height: 1px;
        content: "";
        background: var(--lf-blue);
    }

    .lf-section-heading h2 {
        margin: 12px 0 10px;
        color: var(--lf-navy);
        font-size: clamp(29px, 3.8vw, 43px);
        font-weight: 740;
        letter-spacing: -0.055em;
        line-height: 1.16;
    }

    .lf-section-heading p {
        margin: 0;
        color: var(--lf-muted);
        font-size: 14px;
        line-height: 1.75;
    }

    .lf-compare {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 18px;
    }

    .lf-compare-card {
        padding: 25px 27px;
        border: 1px solid var(--lf-line);
        border-radius: 13px;
        background: #fff;
    }

    .lf-compare-card.lf-compare-highlight {
        border-color: #cbdcc9;
        background: linear-gradient(140deg, #f1f7ed, #fcfdf9 75%);
    }

    .lf-compare-card h3 {
        margin: 0 0 19px;
        color: var(--lf-navy);
        font-size: 16px;
        letter-spacing: -0.025em;
    }

    .lf-check-list {
        display: grid;
        gap: 14px;
        margin: 0;
        padding: 0;
        list-style: none;
    }

    .lf-check-list li {
        display: flex;
        align-items: flex-start;
        gap: 10px;
        color: #555555;
        font-size: 12px;
        line-height: 1.55;
    }

    .lf-check-list .lf-icon {
        width: 17px;
        height: 17px;
        margin-top: 1px;
        color: #888888;
    }

    .lf-compare-highlight .lf-check-list .lf-icon {
        color: var(--lf-blue);
    }

    .lf-feature-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 15px;
    }

    .lf-feature-card {
        min-height: 190px;
        padding: 22px;
        border: 1px solid #e5e5e5;
        border-radius: 12px;
        background: #fff;
        transition: border-color 180ms ease, box-shadow 180ms ease, transform 180ms ease;
    }

    .lf-feature-card:hover {
        transform: translateY(-3px);
        border-color: #c9c9c9;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.07);
    }

    .lf-feature-icon {
        width: 39px;
        height: 39px;
        display: grid;
        place-items: center;
        margin-bottom: 17px;
        border: 1px solid #dce8d8;
        border-radius: 10px;
        background: #edf4e8;
        color: var(--lf-blue);
        font-size: 7px;
        font-weight: 850;
        letter-spacing: 0.035em;
    }

    .lf-feature-icon .lf-icon {
        width: 20px;
        height: 20px;
    }

    .lf-feature-card h3 {
        margin: 0 0 7px;
        color: var(--lf-navy);
        font-size: 14px;
        font-weight: 680;
        letter-spacing: -0.025em;
    }

    .lf-feature-card p {
        margin: 0;
        color: var(--lf-muted);
        font-size: 11px;
        line-height: 1.7;
    }

    .lf-steps {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 22px;
        position: relative;
    }

    .lf-steps::before {
        position: absolute;
        top: 24px;
        left: 16%;
        right: 16%;
        height: 1px;
        content: "";
        background: linear-gradient(90deg, #d8e6d3, #91b783, #d8e6d3);
    }

    .lf-step {
        position: relative;
        z-index: 1;
        padding: 0 18px;
        text-align: center;
    }

    .lf-step-number {
        width: 48px;
        height: 48px;
        display: grid;
        place-items: center;
        margin: 0 auto 17px;
        border: 1px solid #dfe7df;
        border-radius: 14px;
        background: #fff;
        box-shadow: 0 0 0 7px #f1f5ee;
        color: var(--lf-blue);
        font-size: 12px;
        font-weight: 760;
    }

    .lf-step h3 {
        margin: 0 0 7px;
        color: var(--lf-navy);
        font-size: 15px;
        letter-spacing: -0.025em;
    }

    .lf-step p {
        max-width: 290px;
        margin: 0 auto;
        color: var(--lf-muted);
        font-size: 11px;
        line-height: 1.7;
    }

    .lf-architecture {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px;
        align-items: stretch;
    }

    .lf-layer {
        position: relative;
        padding: 21px 17px;
        border: 1px solid #e5e5e5;
        border-radius: 11px;
        background: #fff;
    }

    .lf-layer:not(:last-child)::after {
        position: absolute;
        top: 28px;
        right: -17px;
        z-index: 2;
        width: 20px;
        height: 1px;
        content: "";
        background: #aaaaaa;
    }

    .lf-layer-index {
        display: block;
        margin-bottom: 11px;
        color: #777777;
        font-size: 9px;
        font-weight: 750;
        letter-spacing: 0.12em;
    }

    .lf-layer h3 {
        margin: 0 0 11px;
        color: var(--lf-navy);
        font-size: 13px;
        letter-spacing: -0.02em;
    }

    .lf-layer ul {
        display: grid;
        gap: 7px;
        margin: 0;
        padding: 0;
        list-style: none;
    }

    .lf-layer li {
        color: var(--lf-muted);
        font-size: 10px;
    }

    .lf-layer li::before {
        margin-right: 7px;
        color: var(--lf-blue);
        content: "•";
    }

    .lf-architecture-note {
        margin: 16px 0 0;
        color: #777777;
        font-size: 10px;
        text-align: center;
    }

    .lf-showcases {
        display: grid;
        gap: 18px;
    }

    .lf-showcase {
        display: grid;
        grid-template-columns: 0.9fr 1.1fr;
        align-items: center;
        gap: clamp(30px, 6vw, 70px);
        padding: 24px;
        border: 1px solid #e6e6e6;
        border-radius: 14px;
        background: #fff;
    }

    .lf-showcase:nth-child(even) .lf-showcase-copy {
        order: 2;
    }

    .lf-showcase:nth-child(even) .lf-mock-window {
        order: 1;
    }

    .lf-showcase-copy .lf-eyebrow {
        font-size: 9px;
    }

    .lf-showcase-copy h3 {
        margin: 10px 0 9px;
        color: var(--lf-navy);
        font-size: 22px;
        font-weight: 720;
        letter-spacing: -0.045em;
    }

    .lf-showcase-copy p {
        margin: 0;
        color: var(--lf-muted);
        font-size: 12px;
        line-height: 1.75;
    }

    .lf-mock-window {
        min-height: 190px;
        overflow: hidden;
        border: 1px solid #e3e3e3;
        border-radius: 10px;
        background: #fafafa;
    }

    .lf-mock-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 13px;
        border-bottom: 1px solid #e8e8e8;
        color: #333333;
        font-size: 9px;
        font-weight: 650;
    }

    .lf-mock-label {
        color: #888888;
        font-size: 8px;
        font-weight: 600;
    }

    .lf-live-mock {
        min-height: 147px;
        display: grid;
        grid-template-columns: 1fr 105px;
        gap: 10px;
        padding: 12px;
    }

    .lf-mock-video {
        min-height: 120px;
        display: grid;
        place-items: center;
        border-radius: 7px;
        background: linear-gradient(145deg, #1d3828, #426548);
        color: #cccccc;
    }

    .lf-mock-video .lf-icon {
        width: 30px;
        height: 30px;
    }

    .lf-mock-stats {
        display: grid;
        gap: 7px;
    }

    .lf-mock-stat {
        padding: 8px;
        border: 1px solid #e8e8e8;
        border-radius: 6px;
        background: white;
    }

    .lf-mock-stat span {
        display: block;
        color: #777777;
        font-size: 7px;
    }

    .lf-mock-stat strong {
        color: var(--lf-navy);
        font-size: 12px;
    }

    .lf-history-mock {
        padding: 14px;
    }

    .lf-history-chart {
        height: 92px;
        display: flex;
        align-items: end;
        gap: 10px;
        padding: 11px 16px 0;
        border-bottom: 1px solid #dedede;
    }

    .lf-history-chart span {
        width: 15%;
        border-radius: 4px 4px 0 0;
        background: linear-gradient(180deg, #777777, #222222);
        opacity: 0.82;
    }

    .lf-history-chart span:nth-child(1) { height: 38%; }
    .lf-history-chart span:nth-child(2) { height: 55%; }
    .lf-history-chart span:nth-child(3) { height: 47%; }
    .lf-history-chart span:nth-child(4) { height: 75%; }
    .lf-history-chart span:nth-child(5) { height: 66%; }
    .lf-history-chart span:nth-child(6) { height: 88%; }

    .lf-mock-footnote {
        margin: 8px 0 0;
        color: #888888;
        font-size: 8px;
        text-align: right;
    }

    .lf-final-cta {
        position: relative;
        overflow: hidden;
        margin: 30px 0 68px;
        padding: 58px 25px;
        border-radius: 16px;
        background: radial-gradient(ellipse at 84% 8%, rgba(155, 210, 115, 0.22), transparent 36%), linear-gradient(115deg, #173a2b, #234b34);
        color: #fff;
        text-align: center;
    }

    .lf-final-cta::after {
        position: absolute;
        top: -110px;
        right: -70px;
        width: 300px;
        height: 300px;
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 50%;
        content: "";
        box-shadow: 0 0 0 35px rgba(255, 255, 255, 0.035), 0 0 0 70px rgba(255, 255, 255, 0.025);
        pointer-events: none;
    }

    .lf-final-cta h2 {
        position: relative;
        z-index: 1;
        margin: 0 0 9px;
        color: #fff;
        font-size: clamp(30px, 4vw, 43px);
        font-weight: 740;
        letter-spacing: -0.055em;
    }

    .lf-final-cta p {
        position: relative;
        z-index: 1;
        max-width: 540px;
        margin: 0 auto 22px;
        color: #dce8dc;
        font-size: 13px;
        line-height: 1.7;
    }

    .lf-final-cta .lf-button {
        position: relative;
        z-index: 1;
        background: #d8f6a7;
        box-shadow: none;
        color: #173a2b !important;
    }

    .lf-final-cta .lf-button:hover {
        background: #e9f5d9;
    }

    .lf-cta-note {
        position: relative;
        z-index: 1;
        display: block;
        margin-top: 12px;
        color: #c4d6c6;
        font-size: 10px;
        letter-spacing: 0.07em;
    }

    .lf-footer {
        display: grid;
        grid-template-columns: 1.4fr 0.75fr 0.75fr;
        gap: 35px;
        padding: 0 0 28px;
    }

    .lf-footer-brand p {
        max-width: 300px;
        margin: 12px 0 0;
        color: var(--lf-muted);
        font-size: 11px;
        line-height: 1.65;
    }

    .lf-footer h3 {
        margin: 3px 0 12px;
        color: var(--lf-navy);
        font-size: 11px;
        font-weight: 700;
    }

    .lf-footer-links {
        display: grid;
        justify-items: start;
        gap: 8px;
        color: var(--lf-muted);
        font-size: 10px;
    }

    .lf-footer-bottom {
        display: flex;
        justify-content: space-between;
        gap: 15px;
        padding: 17px 0 24px;
        border-top: 1px solid #e5e5e5;
        color: #888888;
        font-size: 9px;
    }

    @keyframes lf-rise {
        from { opacity: 0; transform: translateY(9px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes lf-reveal {
        from { opacity: 0; transform: translateY(12px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @supports (animation-timeline: view()) {
        .lf-section-inner {
            animation: lf-reveal linear both;
            animation-timeline: view();
            animation-range: entry 0% entry 22%;
        }
    }

    @media (max-width: 960px) {
        .lf-hero {
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            padding-top: 60px;
        }

        .lf-preview-content {
            grid-template-columns: minmax(0, 1fr) 130px;
        }

        .lf-athlete-scene {
            min-height: 260px;
        }

    }

    @media (max-width: 760px) {
        .lf-hero {
            grid-template-columns: 1fr;
            gap: 40px;
            padding: 48px 0 50px;
        }

        .lf-hero-copy {
            max-width: 600px;
        }

        .lf-preview-wrap {
            width: min(620px, 100%);
            margin: 0 auto;
        }

        .lf-tech-strip {
            grid-template-columns: 1fr;
            gap: 12px;
            padding: 19px;
        }

        .lf-tech-list {
            justify-content: flex-start;
        }

        .lf-section {
            padding: 70px 0;
        }

        .lf-section-soft {
            margin-right: -1rem;
            margin-left: -1rem;
            padding-right: 1rem;
            padding-left: 1rem;
        }

        .lf-feature-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }

        .lf-architecture {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }

        .lf-layer:not(:last-child)::after {
            display: none;
        }

        .lf-showcase {
            gap: 22px;
        }
    }

    @media (max-width: 560px) {
        .lf-hero h1 {
            font-size: clamp(40px, 12vw, 55px);
        }

        .lf-lead {
            font-size: 14px;
        }

        .lf-capabilities {
            display: grid;
            gap: 10px;
        }

        .lf-preview-content {
            grid-template-columns: minmax(0, 1fr) 118px;
            gap: 8px;
            padding: 9px;
        }

        .lf-athlete-scene {
            min-height: 238px;
        }

        .lf-stat-card,
        .lf-feedback {
            padding: 9px 8px;
        }

        .lf-compare,
        .lf-feature-grid,
        .lf-steps,
        .lf-architecture {
            grid-template-columns: 1fr;
        }

        .lf-compare-card {
            padding: 21px;
        }

        .lf-feature-card {
            min-height: 0;
        }

        .lf-steps {
            gap: 28px;
        }

        .lf-steps::before {
            top: 24px;
            bottom: 25px;
            left: 50%;
            right: auto;
            width: 1px;
            height: auto;
        }

        .lf-step {
            padding: 0 12px;
        }

        .lf-step-number {
            margin-bottom: 13px;
        }

        .lf-showcase {
            grid-template-columns: 1fr;
            padding: 19px;
        }

        .lf-showcase:nth-child(even) .lf-showcase-copy,
        .lf-showcase:nth-child(even) .lf-mock-window {
            order: initial;
        }

        .lf-showcase-copy h3 {
            font-size: 20px;
        }

        .lf-final-cta {
            margin: 20px 0 52px;
            padding: 45px 20px;
        }

        .lf-footer {
            grid-template-columns: 1fr 1fr;
            gap: 25px 15px;
        }

        .lf-footer-brand {
            grid-column: 1 / -1;
        }

        .lf-footer-bottom {
            flex-direction: column;
            gap: 5px;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        html:has(.lf-page) {
            scroll-behavior: auto !important;
        }

        .lf-page *,
        .lf-page *::before,
        .lf-page *::after {
            scroll-behavior: auto !important;
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
    }

    html:has(.lf-page) {
        scroll-behavior: smooth;
    }

    .lf-page[data-theme="dark"] {
        --lf-navy: #f1f7ef;
        --lf-blue: #b9e58e;
        --lf-electric: #b9e58e;
        --lf-ink: #e9f1e9;
        --lf-muted: #b5c2b6;
        --lf-line: #34463a;
        --lf-soft: #1b2a20;
        color: var(--lf-ink);
    }

    .lf-page[data-theme="dark"] .lf-product-window,
    .lf-page[data-theme="dark"] .lf-stat-card,
    .lf-page[data-theme="dark"] .lf-compare-card,
    .lf-page[data-theme="dark"] .lf-feature-card,
    .lf-page[data-theme="dark"] .lf-step-number,
    .lf-page[data-theme="dark"] .lf-layer,
    .lf-page[data-theme="dark"] .lf-showcase,
    .lf-page[data-theme="dark"] .lf-mock-window,
    .lf-page[data-theme="dark"] .lf-mock-stat,
    .lf-page[data-theme="dark"] .lf-button-secondary,
    .lf-page[data-theme="dark"] .lf-tech-list span {
        border-color: #34463a;
        background: #19271e;
        color: #e9f1e9;
    }

    .lf-page[data-theme="dark"] .lf-tech-strip,
    .lf-page[data-theme="dark"] .lf-section-soft,
    .lf-page[data-theme="dark"] .lf-feature-icon,
    .lf-page[data-theme="dark"] .lf-feedback {
        border-color: #34463a;
        background: #1b2a20;
    }

    .lf-page[data-theme="dark"] :is(
        .lf-window-top,
        .lf-tech-strip p,
        .lf-compare-card h3,
        .lf-feature-card h3,
        .lf-step h3,
        .lf-layer h3,
        .lf-showcase-copy h3,
        .lf-mock-top,
        .lf-footer h3
    ) { color: #e9f1e9; }

    .lf-page[data-theme="dark"] :is(
        .lf-check-list li,
        .lf-feature-card p,
        .lf-step p,
        .lf-layer li,
        .lf-showcase-copy p,
        .lf-footer-brand p,
        .lf-footer-links
    ) { color: #b5c2b6; }

    .lf-page[data-theme="dark"] :is(
        .lf-capabilities,
        .lf-stat-label,
        .lf-demo-disclaimer,
        .lf-architecture-note,
        .lf-cta-note
    ) { color: #b5c2b6; }

    .lf-page[data-theme="dark"] .lf-status-good { color: #b9e58e; }
    .lf-page[data-theme="dark"] .lf-stat-value small { color: #a4b3a5; }
    .lf-page[data-theme="dark"] .lf-demo-tag { background: #263a2b; color: #dce8dc; }

    .lf-page[data-theme="dark"] .lf-compare-highlight {
        border-color: #456447;
        background: linear-gradient(140deg, #243b2a, #19271e 75%);
    }

    .lf-page[data-theme="dark"] .lf-footer-bottom { border-color: #34463a; }
    .lf-page[data-theme="dark"] .lf-button-secondary:hover { background: #263a2b; }
    .lf-page[data-theme="dark"] .lf-mock-top { border-color: #34463a; }
    .lf-page[data-theme="dark"] .lf-feedback-title,
    .lf-page[data-theme="dark"] .lf-feedback p { color: #dce8dc; }
    .lf-page[data-theme="dark"] .lf-final-cta .lf-button { background: #d8f6a7; color: #173a2b !important; }
    .lf-page[data-theme="dark"] .lf-final-cta .lf-button:hover { background: #e9f5d9; }
</style>

<svg class="lf-icons" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <symbol id="lf-mark" viewBox="0 0 24 24">
        <path d="M4 13.5h3.2l2.2-6 4.1 10 2.2-5H20"/>
        <path d="M4 19.5h16"/>
    </symbol>
    <symbol id="lf-arrow" viewBox="0 0 24 24">
        <path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>
    </symbol>
    <symbol id="lf-camera" viewBox="0 0 24 24">
        <path d="M4 7.5h3l1.5-2h7l1.5 2h3A1.5 1.5 0 0 1 21.5 9v9A1.5 1.5 0 0 1 20 19.5H4A1.5 1.5 0 0 1 2.5 18V9A1.5 1.5 0 0 1 4 7.5Z"/>
        <circle cx="12" cy="13.5" r="3.5"/>
    </symbol>
    <symbol id="lf-activity" viewBox="0 0 24 24">
        <path d="M3 12h4l2.4-7 4.2 14 2.4-7H21"/>
    </symbol>
    <symbol id="lf-repeat" viewBox="0 0 24 24">
        <path d="m17 2 4 4-4 4"/><path d="M3 11V9a3 3 0 0 1 3-3h15"/>
        <path d="m7 22-4-4 4-4"/><path d="M21 13v2a3 3 0 0 1-3 3H3"/>
    </symbol>
    <symbol id="lf-chart" viewBox="0 0 24 24">
        <path d="M4 19.5h16"/><path d="M6.5 16v-4"/><path d="M11 16V6"/>
        <path d="M15.5 16v-7"/><path d="M20 16v-2"/>
    </symbol>
    <symbol id="lf-message" viewBox="0 0 24 24">
        <path d="M20.5 11.5a8.3 8.3 0 0 1-8.5 8.1 9.4 9.4 0 0 1-4-.9l-4.5 1.1 1.2-4.1a7.8 7.8 0 0 1-1.2-4.2 8.3 8.3 0 0 1 8.5-8.1 8.3 8.3 0 0 1 8.5 8.1Z"/>
        <path d="M8 11.5h.01M12 11.5h.01M16 11.5h.01"/>
    </symbol>
    <symbol id="lf-check" viewBox="0 0 24 24">
        <path d="m5 12.5 4.5 4.5L19 7"/>
    </symbol>
    <symbol id="lf-minus" viewBox="0 0 24 24">
        <path d="M5 12h14"/>
    </symbol>
    <symbol id="lf-spark" viewBox="0 0 24 24">
        <path d="m12 3 1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7L12 3Z"/>
        <path d="m19 16 .8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16Z"/>
    </symbol>
    <symbol id="lf-menu" viewBox="0 0 24 24">
        <path d="M4 7h16M4 12h16M4 17h16"/>
    </symbol>
</svg>

<div class="lf-page" id="top" data-theme="light">
    <main>
        <section class="lf-hero" aria-labelledby="lf-hero-title">
            <div class="lf-hero-copy">
                <span class="lf-eyebrow">Your in-gym workout companion</span>
                <h1 id="lf-hero-title">Less counting.<br><span>More lifting.</span><br>Form cues, live.</h1>
                <p class="lf-lead">Keep your rhythm. LiveFit counts reps and offers simple camera-based form cues while you train.</p>
                <div class="lf-hero-actions">
                    <a class="lf-button" href="?page=Dashboard&amp;demo=true">Try the demo <svg class="lf-icon" aria-hidden="true"><use href="#lf-arrow"></use></svg></a>
                    <a class="lf-button-secondary" href="?page=Sign+Up">Create an account</a>
                </div>
                <div class="lf-capabilities" aria-label="Core capabilities">
                    <span><svg class="lf-icon" aria-hidden="true"><use href="#lf-activity"></use></svg>Live spoken cues</span>
                    <span><svg class="lf-icon" aria-hidden="true"><use href="#lf-check"></use></svg>Automatic rep counting</span>
                    <span><svg class="lf-icon" aria-hidden="true"><use href="#lf-chart"></use></svg>Workout history</span>
                </div>
            </div>

            <div class="lf-preview-wrap" aria-label="Example live workout with coach tips">
                <div class="lf-preview-glow"></div>
                <div class="lf-product-window">
                    <div class="lf-window-top">
                        <div class="lf-window-title"><svg class="lf-icon" aria-hidden="true"><use href="#lf-activity"></use></svg>Live workout assistance</div>
                        <span class="lf-demo-tag">DEMO PREVIEW</span>
                    </div>
                    <div class="lf-preview-content">
                        <div class="lf-athlete-scene">
                            <div class="lf-scene-grid"></div>
                            <span class="lf-scene-label">Your coach follows your movement</span>
                            <img class="lf-pose" src="/app/static/hero-workout.jpg" alt="A person performing a dumbbell bicep curl in a gym">
                            <span class="lf-angle lf-angle-hip">COACH <strong>LIVE</strong></span>
                            <span class="lf-angle lf-angle-knee">REPS <strong>08</strong></span>
                            <span class="lf-scene-foot">
                                Illustrative values ·
                                <a href="https://commons.wikimedia.org/wiki/File:First_Lt._Jennifer_Silvers_does_bicep_curls_at_Air_Station_Fitness_Center_USMC-110816-F-2786W-001.jpg" target="_blank" rel="noopener noreferrer">U.S. Marine Corps photo by Cpl. Courtney C. White · Public domain</a>
                            </span>
                        </div>
                        <div class="lf-preview-side">
                            <div class="lf-stat-card">
                                <span class="lf-stat-label">Repetitions</span>
                                <div class="lf-stat-value">08 <small>example</small></div>
                            </div>
                            <div class="lf-stat-card">
                                <span class="lf-stat-label">Coach view</span>
                                <span class="lf-status-good">Good</span>
                            </div>
                            <div class="lf-feedback">
                                <div class="lf-feedback-title"><svg class="lf-icon" aria-hidden="true"><use href="#lf-spark"></use></svg>Your coach says</div>
                                <p>Keep your upper arm still while you curl.</p>
                            </div>
                        </div>
                    </div>
                    <p class="lf-demo-disclaimer">Illustrative preview — your workout will look different</p>
                </div>
            </div>
        </section>

        <section class="lf-tech-strip" aria-label="Workout features">
            <p>Simple support for every workout</p>
            <div class="lf-tech-list">
                <span>Live coach</span><span>Spoken tips</span><span>Rep counting</span>
                <span>Workout history</span>
            </div>
        </section>

        <section class="lf-section" id="about" aria-labelledby="lf-about-title">
            <div class="lf-section-inner">
                <div class="lf-section-heading">
                    <span class="lf-eyebrow">A more informed workout</span>
                    <h2 id="lf-about-title">Your form matters. Every rep counts.</h2>
                    <p>Working out without understanding your technique can make it difficult to identify mistakes and measure improvement.</p>
                </div>
                <div class="lf-compare">
                    <article class="lf-compare-card">
                        <h3>Working out on your own</h3>
                        <ul class="lf-check-list">
                            <li><svg class="lf-icon" aria-hidden="true"><use href="#lf-minus"></use></svg>Hard to notice how each movement feels.</li>
                            <li><svg class="lf-icon" aria-hidden="true"><use href="#lf-minus"></use></svg>Counting repetitions manually can interrupt your workout flow.</li>
                            <li><svg class="lf-icon" aria-hidden="true"><use href="#lf-minus"></use></svg>Limited feedback when you train by yourself.</li>
                        </ul>
                    </article>
                    <article class="lf-compare-card lf-compare-highlight">
                        <h3>With your LiveFit coach</h3>
                        <ul class="lf-check-list">
                            <li><svg class="lf-icon" aria-hidden="true"><use href="#lf-check"></use></svg>Hear a simple cue when your movement needs attention.</li>
                            <li><svg class="lf-icon" aria-hidden="true"><use href="#lf-check"></use></svg>Keep count without interrupting your workout.</li>
                            <li><svg class="lf-icon" aria-hidden="true"><use href="#lf-check"></use></svg>Come back to your recent workouts anytime.</li>
                        </ul>
                    </article>
                </div>
            </div>
        </section>

        <section class="lf-section lf-section-soft" id="features" aria-labelledby="lf-features-title">
            <div class="lf-section-inner">
                <div class="lf-section-heading">
                    <span class="lf-eyebrow">Made for your training</span>
                    <h2 id="lf-features-title">A little guidance goes a long way.</h2>
                    <p>Start moving, listen for a helpful cue, and keep your progress together.</p>
                </div>
                <div class="lf-feature-grid">
                    <article class="lf-feature-card">
                        <span class="lf-feature-icon" aria-hidden="true">LIVE</span>
                        <h3>Live coaching</h3>
                        <p>Choose an exercise and get short, spoken movement cues while you train.</p>
                    </article>
                    <article class="lf-feature-card">
                        <span class="lf-feature-icon" aria-hidden="true">FORM</span>
                        <h3>Clear form tips</h3>
                        <p>Get exercise-specific suggestions based on the movement your camera can see.</p>
                    </article>
                    <article class="lf-feature-card">
                        <span class="lf-feature-icon" aria-hidden="true">REP</span>
                        <h3>Automatic rep counting</h3>
                        <p>Keep your attention on the workout while your coach counts along.</p>
                    </article>
                    <article class="lf-feature-card">
                        <span class="lf-feature-icon" aria-hidden="true">LOG</span>
                        <h3>Workout history</h3>
                        <p>Revisit your recent workouts and see how many reps you completed.</p>
                    </article>
                    <article class="lf-feature-card">
                        <span class="lf-feature-icon" aria-hidden="true">ASK</span>
                        <h3>A coach you can ask</h3>
                        <p>Ask a question during a workout and hear your coach’s reply.</p>
                    </article>
                </div>
            </div>
        </section>

        <section class="lf-section" id="how-it-works" aria-labelledby="lf-steps-title">
            <div class="lf-section-inner">
                <div class="lf-section-heading">
                    <span class="lf-eyebrow">Simple by design</span>
                    <h2 id="lf-steps-title">Your workout, in three simple steps.</h2>
                    <p>Start moving, get a helpful cue, and review your progress whenever you like.</p>
                </div>
                <div class="lf-steps">
                    <article class="lf-step">
                        <span class="lf-step-number">01</span>
                        <h3>Choose your workout</h3>
                        <p>Choose an exercise and set up your camera for live guidance.</p>
                    </article>
                    <article class="lf-step">
                        <span class="lf-step-number">02</span>
                        <h3>Move at your pace</h3>
                        <p>Your coach follows along and speaks up with a simple tip when needed.</p>
                    </article>
                    <article class="lf-step">
                        <span class="lf-step-number">03</span>
                        <h3>See your progress</h3>
                        <p>Check your rep count and come back to your recent workouts.</p>
                    </article>
                </div>
            </div>
        </section>

        <section class="lf-section" id="technology" aria-labelledby="lf-experience-title">
            <div class="lf-section-inner">
                <div class="lf-section-heading">
                    <span class="lf-eyebrow">One connected experience</span>
                    <h2 id="lf-experience-title">More than just counting repetitions.</h2>
                    <p>Get live coaching, ask your coach, and revisit a recent workout.</p>
                </div>
                <div class="lf-showcases">
                    <article class="lf-showcase">
                        <div class="lf-showcase-copy">
                            <span class="lf-eyebrow">01 / Live workout assistance</span>
                            <h3>Get feedback while you train.</h3>
                            <p>Follow your movement on screen while your coach gives spoken tips in the moment.</p>
                        </div>
                        <div class="lf-mock-window" aria-label="Illustrative live coaching interface">
                            <div class="lf-mock-top"><span>Live coaching</span><span class="lf-mock-label">Illustrative interface</span></div>
                            <div class="lf-live-mock">
                                <div class="lf-mock-video"><svg class="lf-icon" aria-hidden="true"><use href="#lf-activity"></use></svg></div>
                                <div class="lf-mock-stats">
                                    <div class="lf-mock-stat"><span>REPETITIONS</span><strong>—</strong></div>
                                    <div class="lf-mock-stat"><span>COACH</span><strong>—</strong></div>
                                    <div class="lf-mock-stat"><span>STATUS</span><strong>—</strong></div>
                                </div>
                            </div>
                        </div>
                    </article>
                    <article class="lf-showcase">
                        <div class="lf-showcase-copy">
                            <span class="lf-eyebrow">02 / Training insights</span>
                            <h3>Pick up where you left off.</h3>
                            <p>See your recent workouts and remember how many reps you completed.</p>
                        </div>
                        <div class="lf-mock-window" aria-label="Illustrative workout history interface">
                            <div class="lf-mock-top"><span>Workout history</span><span class="lf-mock-label">Illustrative interface</span></div>
                            <div class="lf-history-mock">
                                <div class="lf-history-chart" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span><span></span></div>
                                <p class="lf-mock-footnote">Your recent workouts appear here</p>
                            </div>
                        </div>
                    </article>
                </div>
            </div>
        </section>

        <section class="lf-final-cta" aria-labelledby="lf-cta-title">
            <h2 id="lf-cta-title">Make every rep count.</h2>
            <p>Step in front of your camera and let your coach guide you through your next workout.</p>
            <a class="lf-button" href="?page=Dashboard&amp;demo=true">Try the demo <svg class="lf-icon" aria-hidden="true"><use href="#lf-arrow"></use></svg></a>
            <span class="lf-cta-note">One workout at a time.</span>
        </section>
    </main>

    <footer>
        <div class="lf-footer">
            <div class="lf-footer-brand">
                <a class="lf-brand" href="?page=Home" aria-label="LiveFit AI home">
                    <span class="lf-brand-mark"><img src="/app/static/livefit-mark.svg" alt=""></span>
                    <span>LiveFit AI</span>
                </a>
                <p>Simple guidance for better workouts.</p>
            </div>
            <div>
                <h3>Product</h3>
                <nav class="lf-footer-links" aria-label="Product links">
                    <a href="#features">Features</a>
                    <a href="#how-it-works">How It Works</a>
                    <a href="#technology">Live preview</a>
                </nav>
            </div>
            <div>
                <h3>Project</h3>
                <nav class="lf-footer-links" aria-label="Project links">
                    <a href="?page=Dashboard&amp;demo=true">Try demo</a>
                </nav>
            </div>
        </div>
        <div class="lf-footer-bottom">
            <span>© 2026 LiveFit AI.</span>
            <span>Movement guidance is an estimate, not medical advice.</span>
        </div>
    </footer>
</div>
"""


def render_landing_page(
    dark_mode: bool,
    home_url: str,
    demo_url: str,
    signup_url: str,
) -> None:
    theme = "dark" if dark_mode else "light"
    page = _LANDING_PAGE.replace('data-theme="light"', f'data-theme="{theme}"', 1)
    photo_path = Path(__file__).resolve().parent / "static" / "hero-workout.jpg"
    photo_data = b64encode(photo_path.read_bytes()).decode("ascii")
    page = page.replace(
        'src="/app/static/hero-workout.jpg"',
        f'src="data:image/jpeg;base64,{photo_data}"',
    )
    page = page.replace(
        'src="/app/static/livefit-mark.svg"',
        f'src="{escape(svg_data_uri("livefit-mark.svg"), quote=True)}"',
    )
    page = page.replace('href="?page=Home"', f'href="{escape(home_url, quote=True)}"')
    page = page.replace(
        'href="?page=Dashboard&amp;demo=true"',
        f'href="{escape(demo_url, quote=True)}"',
    )
    page = page.replace(
        'href="?page=Sign+Up"',
        f'href="{escape(signup_url, quote=True)}"',
    )
    st.html(page)
