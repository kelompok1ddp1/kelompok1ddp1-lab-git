"""
Piko (HeyPiko) — Habit & Energy Pattern Tracker
Entry point utama Streamlit: design tokens Piko, Custom CSS squishy, dan navigasi 4 halaman.
"""

from __future__ import annotations

import html
from datetime import date
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from analytics import get_weekly_consistency
from data_manager import generate_dummy_data, get_log_by_date, load_logs
from piko_engine import get_piko_image_html, get_piko_state, svg_icon
from ui.checkin_view import render_checkin
from ui.dashboard_view import render_dashboard
from ui.history_view import render_history
from ui.home_view import render_home
from ui.insight_view import render_insight
from ui.tour import render_tour
from ui.tutorial import open_tutorial

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "assets" / "piko_logo.png"

st.set_page_config(
    page_title="Piko — Habit & Energy Pattern Tracker",
    page_icon=str(LOGO_PATH) if LOGO_PATH.is_file() else None,
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_custom_css() -> None:
    """Menyuntikkan Design Tokens dunia Piko, tipografi rounded, efek puffy, dan animasi tombol squishy."""
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Nunito:wght@500;600;700;800&display=swap');

/* ================= DESIGN TOKENS DUNIA PIKO ================= */
:root {
    --piko-lavender-light: #E6C6F7;
    --piko-lavender: #CDA8E6;
    --piko-purple: #A062C8;
    --piko-purple-deep: #7B4AA5;
    --piko-ink: #3F1D58;
    --piko-cream: #FBEBE0;
    --piko-blush: #F9B8C2;
    --piko-star: #FFD23F;

    /* Token turunan untuk kontras WCAG AA, permukaan puffy, & motion */
    --piko-ink-muted: #5B3578;
    --piko-surface-soft: rgba(255, 249, 244, 0.90);
    --piko-surface-card: linear-gradient(155deg, #FFF9F5 0%, #F6E6FC 100%);
    --piko-shadow-soft: 0 10px 26px rgba(123, 74, 165, 0.16), inset 0 2px 0 rgba(255, 255, 255, 0.88);
    --piko-shadow-puffy: 0 16px 36px rgba(123, 74, 165, 0.24), inset 0 2.5px 0 rgba(255, 255, 255, 0.92);
    --piko-shadow-btn: 0 7px 18px rgba(123, 74, 165, 0.22), inset 0 2px 0 rgba(255, 255, 255, 0.50);
    --piko-shadow-btn-hover: 0 12px 26px rgba(123, 74, 165, 0.32), inset 0 2px 0 rgba(255, 255, 255, 0.62);
    --piko-ease-squish: cubic-bezier(0.34, 1.56, 0.64, 1);
}

html, body, [class*="css"], p, li, label, span, div {
    font-family: 'Nunito', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--piko-ink);
}

h1, h2, h3, .page-title, .section-heading, .sidebar-brand-title, .cons-big-score, .metric-value {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    color: var(--piko-ink);
}

/* Latar utama lembut: gradasi halus lavender ke cream */
.stApp {
    background:
        radial-gradient(circle at 8% 6%, rgba(230, 198, 247, 0.65) 0%, transparent 42%),
        radial-gradient(circle at 92% 14%, rgba(249, 184, 194, 0.36) 0%, transparent 38%),
        linear-gradient(180deg, #F6E6FA 0%, var(--piko-cream) 36%, #FDF2EA 100%) !important;
}

.block-container {
    padding-top: 1.8rem !important;
    padding-bottom: 3rem !important;
    max-width: 1120px !important;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

/* Sembunyikan ikon tautan (anchor link) bawaan Streamlit di sebelah judul */
[data-testid="stHeaderActionElements"],
a.header-anchor {
    display: none !important;
}

/* Sidebar dunia Piko */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #F3DCF9 0%, #F9E6DF 100%) !important;
    border-right: 1.5px solid var(--piko-lavender) !important;
}

.sidebar-brand-card {
    background: linear-gradient(145deg, #FFFDFB 0%, var(--piko-lavender-light) 100%);
    border: 2px solid var(--piko-lavender);
    border-radius: 26px;
    padding: 16px 16px 14px 16px;
    margin-bottom: 18px;
    box-shadow: var(--piko-shadow-soft);
}

.sidebar-brand-header {
    display: flex;
    align-items: center;
    gap: 12px;
}

.sidebar-brand-logo {
    flex: 0 0 auto;
    background: var(--piko-cream);
    border: 1.5px solid var(--piko-lavender);
    border-radius: 18px;
    padding: 4px;
    box-shadow: inset 0 2px 0 rgba(255, 255, 255, 0.9);
}

.sidebar-brand-title-row {
    display: flex;
    align-items: center;
    gap: 6px;
}

.sidebar-brand-title {
    font-size: 1.42rem;
    font-weight: 800;
    color: var(--piko-purple-deep);
    line-height: 1.1;
    margin: 0;
}

.sidebar-brand-sub {
    font-size: 0.79rem;
    font-weight: 600;
    color: var(--piko-ink-muted);
    margin-top: 2px;
}

.sidebar-mini-status {
    margin-top: 12px;
    padding-top: 10px;
    border-top: 1.5px dashed rgba(160, 98, 200, 0.32);
    font-size: 0.82rem;
    color: var(--piko-ink);
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.sidebar-nav-label {
    font-size: 0.78rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--piko-purple-deep);
    margin: 0 0 8px 4px;
}

/* ================= MOTION TOMBOL SQUISHY ALA PIKO ================= */
div.stButton > button {
    border-radius: 999px !important;
    font-family: 'Nunito', sans-serif !important;
    font-weight: 800 !important;
    font-size: 0.93rem !important;
    padding: 0.62rem 1.25rem !important;
    background: linear-gradient(180deg, #FFFDFB 0%, var(--piko-lavender-light) 100%) !important;
    color: var(--piko-ink) !important;
    border: 2px solid var(--piko-lavender) !important;
    box-shadow: 0 6px 16px rgba(123, 74, 165, 0.16), inset 0 2px 0 rgba(255, 255, 255, 0.9) !important;
    transition:
        transform 210ms var(--piko-ease-squish),
        box-shadow 210ms var(--piko-ease-squish),
        background 180ms ease,
        border-color 180ms ease !important;
    position: relative;
}

div.stButton > button p,
div.stButton > button span {
    color: inherit !important;
    font-weight: 800 !important;
}

div.stButton > button:hover {
    transform: translateY(-2px) scale(1.04) !important;
    background: linear-gradient(180deg, #FFFFFF 0%, #DFB6F5 100%) !important;
    border-color: var(--piko-purple) !important;
    box-shadow: var(--piko-shadow-btn-hover) !important;
}

div.stButton > button:active {
    transform: translateY(1px) scale(0.95) !important;
    box-shadow: 0 3px 8px rgba(123, 74, 165, 0.22), inset 0 2px 4px rgba(63, 29, 88, 0.12) !important;
}

div.stButton > button:focus-visible {
    outline: 3px solid var(--piko-star) !important;
    outline-offset: 3px !important;
    box-shadow: 0 0 0 6px rgba(160, 98, 200, 0.28) !important;
}

/* Tombol CTA Utama: Ungu Primary dengan teks putih/cream kontras tinggi + kilau bintang kecil */
div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--piko-purple) 0%, var(--piko-purple-deep) 100%) !important;
    color: #FFFDFB !important;
    border: 2px solid var(--piko-purple-deep) !important;
    box-shadow: var(--piko-shadow-btn) !important;
}

div.stButton > button[kind="primary"] p,
div.stButton > button[kind="primary"] span {
    color: #FFFDFB !important;
}

div.stButton > button[kind="primary"]::after {
    content: "";
    display: inline-block;
    width: 14px;
    height: 14px;
    margin-left: 7px;
    vertical-align: -2px;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23FFD23F'%3E%3Cpath d='M12 2L14.6 9.4L22 12L14.6 14.6L12 22L9.4 14.6L2 12L9.4 9.4L12 2Z'/%3E%3C/svg%3E");
    background-size: contain;
    background-repeat: no-repeat;
    transition: transform 220ms var(--piko-ease-squish), opacity 180ms ease;
    opacity: 0.92;
}

div.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #AD6FD5 0%, #6D3D96 100%) !important;
    border-color: var(--piko-ink) !important;
    box-shadow: 0 14px 28px rgba(123, 74, 165, 0.38), inset 0 2px 0 rgba(255, 255, 255, 0.45) !important;
}

div.stButton > button[kind="primary"]:hover::after {
    transform: rotate(22deg) scale(1.22);
    opacity: 1;
}

div.stButton > button[kind="primary"]:active {
    transform: translateY(1px) scale(0.95) !important;
}

/* Input form Streamlit lebih lembut & selaras */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div,
div[data-testid="stDateInput"] div[data-baseweb="input"] > div,
div[data-testid="stTimeInput"] div[data-baseweb="input"] > div {
    border-radius: 18px !important;
    border: 1.5px solid var(--piko-lavender) !important;
    background-color: #FFFDFB !important;
    color: var(--piko-ink) !important;
}

div[data-testid="stExpander"],
details[data-testid="stExpander"] {
    margin-top: 4px !important;
}

div[data-testid="stExpander"] details,
details[data-testid="stExpander"] {
    background: var(--piko-surface-soft) !important;
    border: 1.5px solid var(--piko-lavender) !important;
    border-radius: 20px !important;
    box-shadow: var(--piko-shadow-soft);
    overflow: hidden;
}

div[data-testid="stExpander"] [data-testid="stMarkdownContainer"] {
    margin-bottom: 0 !important;
}

div[data-testid="stExpander"] .pk-detail-text:last-child {
    margin-bottom: 0 !important;
}

/* ================= ANIMASI IDLE MASKOT PIKO ================= */
@keyframes pikoFloat {
    0%, 100% {
        transform: translateY(0px);
    }
    50% {
        transform: translateY(-8px);
    }
}

@keyframes pikoStarTwinkle {
    0%, 100% {
        transform: scale(1) rotate(0deg);
        opacity: 0.85;
    }
    50% {
        transform: scale(1.16) rotate(12deg);
        opacity: 1;
    }
}

.piko-mascot-float {
    animation: pikoFloat 3.6s ease-in-out infinite;
    will-change: transform;
}

.piko-mascot-img {
    filter: drop-shadow(0 12px 20px rgba(123, 74, 165, 0.26));
}

.piko-svg-icon {
    display: inline-block;
    vertical-align: -3px;
    flex-shrink: 0;
}

.piko-star-twinkle {
    animation: pikoStarTwinkle 3.2s ease-in-out infinite;
}

/* Hormati prefers-reduced-motion */
@media (prefers-reduced-motion: reduce) {
    .piko-mascot-float,
    .piko-star-twinkle {
        animation: none !important;
    }
    div.stButton > button,
    div.stButton > button::after,
    .piko-battery-fill {
        transition: none !important;
    }
    div.stButton > button:hover,
    div.stButton > button:active {
        transform: none !important;
    }
}

/* ================= HEADER HALAMAN ================= */
.page-header {
    margin-bottom: 0.5rem;
}

.page-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.80rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--piko-purple-deep);
    background: var(--piko-lavender-light);
    border: 1px solid var(--piko-lavender);
    padding: 4px 13px;
    border-radius: 999px;
    margin-bottom: 18px;
}

.page-title {
    font-size: 2.05rem !important;
    font-weight: 800;
    color: var(--piko-ink);
    letter-spacing: -0.015em;
    line-height: 1.15;
    margin: 0 !important;
    padding: 0 !important;
}

.page-subtitle {
    font-size: 0.97rem;
    font-weight: 600;
    color: var(--piko-ink-muted);
    margin: 0 !important;
}

.section-heading {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 1.25rem;
    font-weight: 800;
    color: var(--piko-purple-deep);
    margin-bottom: 0.8rem !important;
}

/* Ilustrasi Piko & Placeholder */
.piko-illustration-box {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    margin: 0 auto;
}

.piko-asset-caption {
    margin-top: 6px;
    background: rgba(255, 253, 251, 0.9);
    border: 1px solid var(--piko-lavender);
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 0.70rem;
    color: var(--piko-ink-muted);
}

/* ================= HERO CARD PIKO ================= */
.piko-hero-card {
    position: relative;
    border-radius: 28px;
    padding: 28px 30px;
    box-shadow: var(--piko-shadow-puffy);
    margin-bottom: 16px;
    overflow: hidden;
}

.piko-hero-deco-top {
    position: absolute;
    top: 16px;
    right: 22px;
    pointer-events: none;
}

.piko-hero-deco-bottom {
    position: absolute;
    bottom: 16px;
    left: 20px;
    pointer-events: none;
    opacity: 0.75;
}

.piko-hero-grid {
    display: flex;
    align-items: center;
    gap: 30px;
    position: relative;
    z-index: 1;
}

.piko-hero-avatar {
    flex: 0 0 auto;
    display: flex;
    justify-content: center;
    align-items: center;
    background: radial-gradient(circle, rgba(255, 255, 255, 0.72) 0%, rgba(230, 198, 247, 0.25) 68%, transparent 100%);
    border-radius: 50%;
    padding: 8px;
}

.piko-hero-content {
    flex: 1 1 auto;
}

.piko-badge-row {
    display: flex;
    flex-wrap: wrap;
    gap: 9px;
    align-items: center;
    margin-bottom: 13px;
}

.piko-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 15px;
    border-radius: 999px;
    font-size: 0.83rem;
    font-weight: 800;
    border: 1.5px solid rgba(123, 74, 165, 0.25);
    box-shadow: inset 0 1.5px 0 rgba(255, 255, 255, 0.65);
}

.piko-context-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.81rem;
    font-weight: 700;
    background: rgba(255, 253, 251, 0.86);
    color: var(--piko-ink);
    border: 1.5px solid var(--piko-lavender);
}

/* Baterai Progress Bar */
.piko-battery-wrap {
    margin-bottom: 14px;
}

.piko-battery-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.85rem;
    color: var(--piko-ink);
    margin-bottom: 6px;
    font-weight: 700;
}

.piko-battery-track {
    width: 100%;
    height: 14px;
    background: rgba(255, 253, 251, 0.88);
    border-radius: 999px;
    overflow: hidden;
    border: 1.5px solid var(--piko-lavender);
    box-shadow: inset 0 2px 4px rgba(63, 29, 88, 0.08);
}

.piko-battery-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, var(--piko-purple) 0%, var(--piko-purple-deep) 100%);
    transition: width 0.35s ease;
}

/* Speech Bubble Piko */
.piko-speech-bubble {
    background: rgba(255, 253, 251, 0.94);
    border-radius: 22px;
    padding: 15px 20px;
    font-size: 0.96rem;
    font-weight: 600;
    line-height: 1.58;
    color: var(--piko-ink);
    border: 1.5px solid var(--piko-lavender);
    box-shadow: 0 6px 16px rgba(123, 74, 165, 0.10), inset 0 2px 0 #FFFFFF;
}

.piko-speech-label {
    font-weight: 800;
    color: var(--piko-purple-deep);
}

/* ================= KARTU PUFFY UMUM ================= */
.soft-card {
    background: var(--piko-surface-card);
    border: 2px solid var(--piko-lavender);
    border-radius: 26px;
    padding: 22px 24px;
    box-shadow: var(--piko-shadow-soft);
    box-sizing: border-box;
    margin-bottom: 14px;
}

.card-top-between {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 10px;
    margin-bottom: 14px;
}

.card-kicker {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.77rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--piko-purple-deep);
    margin-bottom: 4px;
}

/* Weekly Consistency */
.cons-score-row {
    display: flex;
    align-items: baseline;
    gap: 8px;
}

.cons-big-score {
    font-size: 1.75rem;
    font-weight: 800;
    color: var(--piko-ink);
}

.cons-pct {
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--piko-ink-muted);
}

.cons-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.80rem;
    font-weight: 800;
    border: 1.5px solid rgba(123, 74, 165, 0.28);
    white-space: nowrap;
}

.days-strip {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 8px;
    margin: 14px 0 16px 0;
    background: rgba(251, 235, 224, 0.75);
    padding: 12px 10px;
    border-radius: 20px;
    border: 1.5px solid var(--piko-lavender);
}

.day-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
}

.day-label {
    font-size: 0.74rem;
    font-weight: 800;
    color: var(--piko-ink);
}

.day-date {
    font-size: 0.68rem;
    font-weight: 700;
    color: var(--piko-ink-muted);
}

.day-dot {
    width: 38px;
    height: 38px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.80rem;
    font-weight: 800;
}

.day-dot.filled {
    background: linear-gradient(135deg, var(--piko-purple) 0%, var(--piko-purple-deep) 100%);
    color: #FFFDFB;
    box-shadow: 0 5px 12px rgba(123, 74, 165, 0.30), inset 0 1.5px 0 rgba(255, 255, 255, 0.40);
}

.day-dot.today-empty {
    background: #FFF6DA;
    color: var(--piko-ink);
    border: 2px dashed var(--piko-purple);
}

.day-dot.empty {
    background: rgba(255, 253, 251, 0.8);
    color: var(--piko-ink-muted);
    border: 1.5px solid var(--piko-lavender);
}

.cons-footer-row {
    display: flex;
    align-items: center;
    gap: 12px;
}

.cons-mini-mascot {
    flex: 0 0 auto;
}

.cons-support-text {
    font-size: 0.86rem;
    font-weight: 600;
    color: var(--piko-ink-muted);
    line-height: 1.48;
    margin: 0 !important;
}

/* Kartu Misi Piko */
.mission-mini-card {
    background: linear-gradient(155deg, #FFFDFB 0%, #FCE2E7 55%, var(--piko-lavender-light) 100%);
    border-color: var(--piko-blush);
}

.mission-mini-title {
    font-size: 1.22rem;
    font-weight: 800;
    color: var(--piko-ink);
    margin: 2px 0 6px 0 !important;
}

.mission-mini-target {
    font-size: 0.88rem;
    font-weight: 700;
    color: var(--piko-ink);
    background: rgba(255, 253, 251, 0.86);
    border: 1.5px solid var(--piko-blush);
    padding: 9px 14px;
    border-radius: 16px;
    margin-bottom: 12px !important;
}

.mission-progress-label {
    display: flex;
    justify-content: space-between;
    font-size: 0.79rem;
    font-weight: 700;
    color: var(--piko-ink);
    margin-bottom: 5px;
}

.mission-full-card {
    background: linear-gradient(135deg, #FFFDFB 0%, #FCE4E9 52%, var(--piko-lavender-light) 100%);
    border: 2px solid var(--piko-blush);
}

.mission-highlight-target {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: rgba(255, 253, 251, 0.92);
    border: 1.5px solid var(--piko-lavender);
    color: var(--piko-ink);
    font-weight: 800;
    font-size: 0.92rem;
    padding: 8px 16px;
    border-radius: 999px;
    margin-top: 4px;
}

/* Ringkasan Metrik Harian */
.summary-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
}

.metric-tile {
    background: linear-gradient(160deg, #FFFDFB 0%, #F7E8FC 100%);
    border: 2px solid var(--piko-lavender);
    border-radius: 22px;
    padding: 17px 18px;
    box-shadow: var(--piko-shadow-soft);
}

.metric-icon-badge {
    width: 36px;
    height: 36px;
    border-radius: 12px;
    background: var(--piko-lavender-light);
    color: var(--piko-purple-deep);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 8px;
    border: 1px solid var(--piko-lavender);
}

.metric-label {
    font-size: 0.79rem;
    font-weight: 700;
    color: var(--piko-ink-muted);
}

.metric-value {
    font-size: 1.32rem;
    font-weight: 800;
    color: var(--piko-ink);
    margin: 2px 0;
}

.metric-sub {
    font-size: 0.77rem;
    font-weight: 600;
    color: var(--piko-ink-muted);
}

.today-note-box {
    margin-top: 14px;
    background: linear-gradient(135deg, #FFF9EC 0%, #F8E8FC 100%);
    border: 1.5px solid var(--piko-lavender);
    border-radius: 18px;
    padding: 13px 18px;
    font-size: 0.91rem;
    font-weight: 600;
    color: var(--piko-ink);
}

.empty-today-card {
    background: linear-gradient(145deg, #FFFDFB 0%, #F5E3FC 100%);
    border: 2px dashed var(--piko-purple);
    border-radius: 24px;
    padding: 22px 26px;
    box-shadow: var(--piko-shadow-soft);
}

.empty-today-title {
    font-size: 1.06rem;
    font-weight: 800;
    color: var(--piko-purple-deep);
    margin-bottom: 5px;
}

.empty-today-desc {
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--piko-ink);
    margin: 0 0 10px 0 !important;
}

.empty-today-hint {
    font-size: 0.81rem;
    font-weight: 700;
    color: var(--piko-ink-muted);
    background: var(--piko-cream);
    border: 1px solid var(--piko-lavender);
    display: inline-block;
    padding: 5px 12px;
    border-radius: 999px;
}

/* Halaman Check-in */
.form-section-title {
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 1.12rem;
    font-weight: 800;
    color: var(--piko-purple-deep);
    padding-bottom: 6px;
    margin-bottom: 12px;
    border-bottom: 2px solid var(--piko-lavender);
}

.date-status-pill {
    border-radius: 18px;
    padding: 12px 16px;
    font-size: 0.87rem;
    font-weight: 700;
    margin-top: 6px;
}

.date-status-pill.existing {
    background: var(--piko-lavender-light);
    border: 1.5px solid var(--piko-purple);
    color: var(--piko-ink);
}

.date-status-pill.fresh {
    background: #FFF5D6;
    border: 1.5px solid var(--piko-lavender);
    color: var(--piko-ink);
}

.live-preview-card {
    border-radius: 24px;
    padding: 16px 18px;
    margin-top: 0;
    box-sizing: border-box;
    display: flex;
    align-items: center;
    gap: 16px;
    box-shadow: var(--piko-shadow-soft);
}

.live-preview-avatar {
    flex: 0 0 auto;
}

.live-preview-kicker {
    font-size: 0.73rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--piko-purple-deep);
}

.live-preview-status {
    font-size: 0.90rem;
    font-weight: 700;
    color: var(--piko-ink);
    margin: 2px 0 4px 0;
}

.live-preview-msg {
    font-size: 0.84rem;
    font-weight: 600;
    color: var(--piko-ink-muted);
    line-height: 1.45;
}

.celebrate-banner {
    background: linear-gradient(135deg, #FFF5D6 0%, var(--piko-lavender-light) 60%, #FADBE2 100%);
    border: 2px solid var(--piko-purple);
    border-radius: 26px;
    padding: 20px 24px;
    display: flex;
    align-items: center;
    gap: 20px;
    margin-bottom: 14px;
    box-shadow: var(--piko-shadow-puffy);
}

.celebrate-title {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 1.2rem;
    font-weight: 800;
    color: var(--piko-purple-deep);
    margin-bottom: 4px;
}

.celebrate-text {
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--piko-ink);
    margin: 0 !important;
}

/* Halaman Insight */
.insight-hero-card {
    background: linear-gradient(135deg, #FFFDFB 0%, var(--piko-lavender-light) 100%);
    border-color: var(--piko-lavender);
}

.insight-hero-grid {
    display: flex;
    align-items: center;
    gap: 24px;
}

.insight-avatar {
    flex: 0 0 auto;
}

.insight-body {
    flex: 1 1 auto;
}

.insight-title {
    font-size: 1.42rem !important;
    font-weight: 800;
    color: var(--piko-ink);
    line-height: 1.22;
    padding: 0 !important;
    margin: 2px 0 8px 0 !important;
}

.insight-paragraph {
    font-size: 0.94rem;
    font-weight: 600;
    color: var(--piko-ink);
    line-height: 1.58;
    margin: 0 !important;
}

.insight-bullet-list {
    margin: 6px 0 0 0;
    padding-left: 18px;
}

.insight-bullet-item {
    font-size: 0.94rem;
    font-weight: 600;
    color: var(--piko-ink);
    line-height: 1.58;
    margin-bottom: 6px;
}

.corr-mini-card {
    background: linear-gradient(160deg, #FFFDFB 0%, #F7E8FC 100%);
    border: 2px solid var(--piko-lavender);
    border-radius: 22px;
    padding: 15px 16px;
    box-sizing: border-box;
    margin-bottom: 14px;
    box-shadow: var(--piko-shadow-soft);
}

.corr-rank {
    font-size: 0.72rem;
    font-weight: 800;
    text-transform: uppercase;
    color: var(--piko-purple-deep);
    margin-bottom: 4px;
}

.corr-title {
    font-size: 0.86rem;
    font-weight: 800;
    color: var(--piko-ink);
    min-height: 40px;
}

.corr-score-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 8px 0 6px 0;
}

.corr-avg {
    font-size: 0.93rem;
    font-weight: 800;
    color: var(--piko-ink);
}

.corr-pct-pill {
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 800;
    border: 1px solid rgba(123, 74, 165, 0.25);
}

.corr-sub {
    font-size: 0.73rem;
    font-weight: 600;
    color: var(--piko-ink-muted);
}

/* Halaman Riwayat */
.history-card {
    background: linear-gradient(155deg, #FFFDFB 0%, #F8ECFC 100%);
    border: 2px solid var(--piko-lavender);
    border-radius: 22px;
    padding: 16px 20px;
    margin-bottom: 12px;
    box-shadow: var(--piko-shadow-soft);
}

.history-top-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 10px;
}

.history-date-title {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 1.08rem;
    font-weight: 800;
    color: var(--piko-ink);
}

.history-iso-date {
    font-size: 0.80rem;
    font-weight: 600;
    color: var(--piko-ink-muted);
}

.history-chips-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 8px;
}

.habit-chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: rgba(255, 253, 251, 0.92);
    border: 1.5px solid var(--piko-lavender);
    color: var(--piko-ink);
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 0.80rem;
    font-weight: 700;
}

.habit-chip.highlight {
    background: #FFF4CE;
    border-color: var(--piko-purple);
    color: var(--piko-ink);
}

.history-note {
    font-size: 0.87rem;
    font-weight: 600;
    color: var(--piko-ink-muted);
    font-style: italic;
}

.history-note.muted {
    opacity: 0.72;
}

/* Footer dengan Logo Kecil Piko */
.piko-footer {
    margin-top: 2.6rem;
    padding: 10px 24px 10px 14px;
    border-radius: 999px;
    background: rgba(255, 253, 251, 0.76);
    border: 1.5px solid var(--piko-lavender);
    box-shadow: var(--piko-shadow-soft);
    display: flex;
    width: fit-content;
    max-width: 100%;
    margin-left: auto;
    margin-right: auto;
    align-items: center;
    justify-content: center;
    gap: 12px;
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--piko-ink-muted);
}

/* ================= PERBAIKAN LAYOUT & DETAIL ================= */
/* 1. Jarak ikon dan teks di subjudul */
.card-kicker, .form-section-title, .page-eyebrow {
    display: inline-flex !important;
    align-items: center !important;
    gap: 10px !important;
}
.form-section-title { display: flex !important; }
.section-heading {
    display: flex !important;
    align-items: center !important;
    gap: 0 !important;
}
.section-heading > span,
.section-heading > div {
    display: inline-flex;
    align-items: center;
}
.section-heading .piko-svg-icon {
    margin: 0 10px 0 0 !important;
    flex: 0 0 auto;
}
.card-kicker .piko-svg-icon,
.form-section-title .piko-svg-icon, .page-eyebrow .piko-svg-icon {
    margin: 0 !important; vertical-align: middle; flex: 0 0 auto;
}

/* Sejajarkan kartu konsistensi & misi Piko di blok Minggu Ini */
@media (min-width: 769px) {
    .piko-tour-streak,
    .piko-tour-mission {
        min-height: 256px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    /* Sejajarkan baris 1 (Tidur & Energi & Fokus) di halaman Quick Check-in */
    .st-key-ci_sleep_group,
    .st-key-ci_mood_group {
        min-height: 244px;
        box-sizing: border-box;
    }
}

/* 2. Kotak 7 hari: box-sizing dasar (aturan detail ada di blok Checklist 7 hari) */
.days-strip { box-sizing: border-box; }

/* 4. Jarak bawah widget di Quick Check-in (rapat & seimbang) */
.st-key-ci_sleep_group [data-testid="stSlider"],
.st-key-ci_water_group [data-testid="stSlider"],
.st-key-ci_mood_group [data-testid="stSlider"] {
    padding-bottom: 0;
}
.st-key-ci_sleep_group .pk-bar {
    margin-top: -6px;
    margin-bottom: 6px;
}
.st-key-ci_water_group .pk-water {
    margin-top: -12px;
    margin-bottom: 10px;
}
.st-key-ci_mood_group [data-testid="stSlider"] + div { margin-top: 0; }

/* Panduan Cara Pakai (dialog) */
.pk-tut-card { display: flex; align-items: center; gap: 22px; margin: 18px 0 16px 0; padding: 18px 20px; border-radius: 24px; background: var(--piko-surface-card); border: 2px solid var(--piko-lavender); }
.pk-tut-mascot { flex: 0 0 auto; }
.pk-tut-body { flex: 1 1 auto; min-width: 0; }
.pk-tut-title { font-size: 1.4rem; font-weight: 800; margin: 2px 0 6px 0 !important; }
.pk-tut-text { font-size: 0.95rem; font-weight: 600; line-height: 1.6; margin: 0 0 10px 0 !important; }
.pk-tut-tip { display: inline-flex; align-items: center; gap: 8px; padding: 6px 14px; border-radius: 999px; background: #FFF4CE; border: 1.5px solid #E5B72A; font-size: 0.82rem; font-weight: 800; }
@media (max-width: 640px) { .pk-tut-card { flex-direction: column; text-align: center; } }

/* ================= SPACING & HIERARKI (progressive disclosure) ================= */
.pk-section-gap { height: 30px; }
.pk-gap-sm { height: 14px; }
.pk-sr {
    position: absolute; width: 1px; height: 1px; overflow: hidden;
    clip: rect(0 0 0 0); white-space: nowrap;
}

.pk-big-number {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 2.5rem; font-weight: 800; line-height: 1; color: var(--piko-ink);
}
.pk-big-number small { font-size: 1.05rem; font-weight: 700; color: var(--piko-ink-muted); margin-left: 2px; }
.pk-stat-label { font-size: 0.80rem; font-weight: 700; color: var(--piko-ink-muted); margin-top: 3px; }
.pk-viz-sub { font-size: 0.82rem; font-weight: 700; color: var(--piko-ink-muted); }

.pk-stat-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 16px; margin-bottom: 22px; }
.pk-stat {
    background: linear-gradient(160deg, #FFFDFB 0%, #F7E8FC 100%);
    border: 2px solid var(--piko-lavender); border-radius: 22px;
    padding: 18px 20px; box-shadow: var(--piko-shadow-soft);
}
.pk-stat-icon {
    width: 34px; height: 34px; border-radius: 12px; display: inline-flex; align-items: center; justify-content: center;
    background: var(--piko-lavender-light); border: 1px solid var(--piko-lavender); margin-bottom: 8px;
}
.pk-stat-value { font-family: 'Baloo 2', 'Nunito', sans-serif; font-size: 1.85rem; font-weight: 800; color: var(--piko-ink); line-height: 1.1; }

.pk-detail-text { font-size: 0.92rem; font-weight: 600; line-height: 1.6; color: var(--piko-ink); margin: 0 0 6px 0; }
.pk-detail-row { display: flex; align-items: center; gap: 14px; }
.pk-detail-list { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px 20px; margin: 0; }
.pk-detail-list dt { font-size: 0.78rem; font-weight: 700; color: var(--piko-ink-muted); }
.pk-detail-list dd { margin: 2px 0 0 0; font-size: 0.97rem; font-weight: 800; color: var(--piko-ink); }

.piko-hero-message { font-size: 1.08rem; font-weight: 700; line-height: 1.5; color: var(--piko-ink); margin: 14px 0 12px 0 !important; }
.piko-hero-ring { flex: 0 0 auto; }

.pk-today-grid { display: grid; grid-template-columns: 1fr auto; gap: 28px; align-items: center; }
.pk-today-rings { display: flex; gap: 16px; }

/* Kartu input check-in berkelompok */
.st-key-ci_sleep_group, .st-key-ci_water_group, .st-key-ci_activity_group, .st-key-ci_mood_group {
    background: var(--piko-surface-card); border: 2px solid var(--piko-lavender); border-radius: 26px;
    padding: 18px 22px 12px 22px; box-shadow: var(--piko-shadow-soft); margin-bottom: 18px;
}

/* ================= VISUALISASI PROGRES ================= */
@keyframes pkFill { from { transform: scaleY(0); opacity: 0.35; } to { transform: scaleY(1); opacity: 1; } }
@keyframes pkGrow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@keyframes pkPop { 0% { transform: scale(0.82); opacity: 0; } 70% { transform: scale(1.06); opacity: 1; } 100% { transform: scale(1); } }
@keyframes pkHop { 0%, 100% { transform: translateY(0); } 40% { transform: translateY(-5px); } }

/* Gelas air */
.pk-glass-row { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 12px 0; }
.pk-glass { display: block; overflow: visible; }
.pk-glass-outline { fill: rgba(255, 253, 251, 0.55); stroke: var(--piko-purple); stroke-width: 1.8; stroke-linejoin: round; }
.pk-glass-liquid { fill: var(--piko-purple); opacity: 0.88; }
.pk-glass-liquid.is-new {
    transform-box: fill-box; transform-origin: 50% 100%;
    animation: pkFill 0.7s var(--piko-ease-squish) both; animation-delay: calc(var(--i, 0) * 90ms);
}
.pk-glass-shine { stroke: rgba(255, 255, 255, 0.7); stroke-width: 1.6; stroke-linecap: round; fill: none; }
.pk-water.is-complete .pk-glass { animation: pkHop 0.8s var(--piko-ease-squish) 1; }
.pk-water.is-complete .pk-glass:nth-child(2) { animation-delay: 60ms; }
.pk-water.is-complete .pk-glass:nth-child(3) { animation-delay: 120ms; }
.pk-water.is-complete .pk-glass:nth-child(4) { animation-delay: 180ms; }
.pk-water.is-complete .pk-glass:nth-child(5) { animation-delay: 240ms; }
.pk-water.is-complete .pk-glass:nth-child(6) { animation-delay: 300ms; }
.pk-water.is-complete .pk-glass:nth-child(7) { animation-delay: 360ms; }
.pk-water.is-complete .pk-glass:nth-child(8) { animation-delay: 420ms; }
.pk-water.is-compact .pk-glass { width: 22px; height: 27px; }
.pk-viz-caption { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }
.pk-viz-value { font-family: 'Baloo 2', 'Nunito', sans-serif; font-size: 1.5rem; font-weight: 800; color: var(--piko-ink); }
.pk-viz-value small { font-size: 0.9rem; font-weight: 700; color: var(--piko-ink-muted); }
.pk-complete-badge {
    display: inline-flex; align-items: center; gap: 6px; padding: 5px 13px; border-radius: 999px;
    background: var(--piko-star); color: var(--piko-ink); font-size: 0.82rem; font-weight: 800;
    border: 1.5px solid rgba(123, 74, 165, 0.35); animation: pkPop 0.6s var(--piko-ease-squish) both;
}

/* Progress bar */
.pk-bar { margin: 6px 0 4px 0; }
.pk-bar-head { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; margin-bottom: 6px; }
.pk-bar-label { font-size: 0.82rem; font-weight: 700; color: var(--piko-ink-muted); }
.pk-bar-value { font-size: 0.95rem; font-weight: 800; color: var(--piko-ink); }
.pk-bar-track {
    position: relative; height: 16px; border-radius: 999px; overflow: hidden;
    background: var(--piko-lavender-light); border: 1.5px solid var(--piko-lavender);
}
.pk-bar-fill {
    height: 100%; border-radius: 999px; transform-origin: left center;
    background: linear-gradient(90deg, var(--piko-purple) 0%, var(--piko-purple-deep) 100%);
    animation: pkGrow 0.8s var(--piko-ease-squish) both;
}
.pk-bar-star { position: absolute; right: 6px; top: 50%; transform: translateY(-50%); line-height: 0; }
.pk-bar-star svg { width: 12px; height: 12px; }
.pk-bar .pk-viz-sub { margin-top: 6px; }
.pk-bar.is-complete .pk-viz-sub { color: var(--piko-purple-deep); }

/* Ring */
.pk-ring { position: relative; display: inline-flex; flex-direction: column; align-items: center; gap: 6px; }
.pk-ring svg { animation: pkPop 0.7s var(--piko-ease-squish) both; }
.pk-ring-track { stroke: var(--piko-lavender-light); }
.pk-ring-fill { stroke: var(--piko-purple); stroke-linecap: round; }
.pk-ring.is-complete .pk-ring-fill { stroke: var(--piko-star); }
.pk-ring-center {
    position: absolute; top: 0; left: 0; width: var(--pk-ring-size); height: var(--pk-ring-size);
    display: flex; align-items: center; justify-content: center;
}
.pk-ring-value { font-family: 'Baloo 2', 'Nunito', sans-serif; font-size: 1.25rem; font-weight: 800; color: var(--piko-ink); }
.pk-ring-label { font-size: 0.80rem; font-weight: 800; color: var(--piko-ink-muted); }

/* Checklist 7 hari */
[data-testid="stMarkdownContainer"] ul.pk-week,
ul.pk-week {
    display: grid !important;
    grid-template-columns: repeat(7, minmax(0, 1fr)) !important;
    align-items: start;
    gap: 6px !important;
    list-style: none !important;
    margin: 18px 0 4px 0 !important;
    padding: 14px 12px !important;
    box-sizing: border-box;
    background: rgba(251, 235, 224, 0.7);
    border: 1.5px solid var(--piko-lavender);
    border-radius: 20px;
}
[data-testid="stMarkdownContainer"] ul.pk-week > li.pk-day,
ul.pk-week > li.pk-day {
    display: flex !important;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    gap: 8px;
    width: 100%;
    margin: 0 !important;
    padding: 0 !important;
    list-style: none !important;
    min-width: 0;
    box-sizing: border-box;
}
.pk-day-circle {
    box-sizing: border-box;
    flex: 0 0 auto;
    width: 36px;
    max-width: 100%;
    height: auto;
    aspect-ratio: 1 / 1;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #FFFDFB;
    border: 2px solid var(--piko-lavender);
}
.pk-day-circle svg {
    flex: 0 0 auto;
}
.pk-day.is-done .pk-day-circle {
    background: linear-gradient(135deg, var(--piko-purple) 0%, var(--piko-purple-deep) 100%);
    border-color: var(--piko-purple-deep);
    box-shadow: 0 4px 10px rgba(123, 74, 165, 0.28);
    animation: pkPop 0.5s var(--piko-ease-squish) both;
}
.pk-day.is-today .pk-day-circle {
    background: #FFF6DA;
    border: 2px dashed var(--piko-purple);
}
.pk-day-dot {
    width: 9px;
    height: 9px;
    flex: 0 0 auto;
    border-radius: 50%;
    background: var(--piko-purple);
}
.pk-day-name {
    font-size: 0.74rem;
    font-weight: 800;
    color: var(--piko-ink);
    text-align: center;
    line-height: 1.2;
    word-break: normal;
    overflow-wrap: normal;
}

/* Perbandingan 2 kelompok */
.pk-cmp { display: grid; gap: 8px; margin: 10px 0 6px 0; }
.pk-cmp-row { display: grid; grid-template-columns: 96px 1fr 34px; align-items: center; gap: 8px; }
.pk-cmp-label { font-size: 0.74rem; font-weight: 700; color: var(--piko-ink); line-height: 1.2; }
.pk-cmp-track { height: 10px; border-radius: 999px; background: var(--piko-lavender-light); overflow: hidden; display: block; }
.pk-cmp-fill { display: block; height: 100%; border-radius: 999px; transform-origin: left center; animation: pkGrow 0.7s var(--piko-ease-squish) both; }
.pk-cmp-row.is-a .pk-cmp-fill { background: var(--piko-purple-deep); }
.pk-cmp-row.is-b .pk-cmp-fill { background: var(--piko-lavender); }
.pk-cmp-val { font-size: 0.82rem; font-weight: 800; color: var(--piko-ink); text-align: right; }

@media (prefers-reduced-motion: reduce) {
    .pk-glass-liquid.is-new, .pk-bar-fill, .pk-ring svg, .pk-day.is-done .pk-day-circle,
    .pk-cmp-fill, .pk-complete-badge, .pk-water.is-complete .pk-glass {
        animation: none !important;
    }
}

@media (max-width: 768px) {
    .pk-today-grid { grid-template-columns: 1fr; }
    .pk-today-rings { justify-content: center; }
    .piko-hero-ring { align-self: center; }
    .pk-detail-row { flex-direction: column; text-align: center; }
    .pk-big-number { font-size: 2.1rem; }
}

/* Responsif layar mobile & tablet */
@media (max-width: 768px) {
    .piko-hero-grid, .insight-hero-grid, .celebrate-banner, .live-preview-card {
        flex-direction: column;
        text-align: center;
    }
    .summary-grid {
        grid-template-columns: repeat(2, 1fr);
    }
    .page-title {
        font-size: 1.55rem !important;
    }
    .piko-footer {
        border-radius: 22px;
        flex-wrap: wrap;
        text-align: center;
    }
}
</style>
""",
        unsafe_allow_html=True,
    )


def render_sidebar(logs: list[dict], current_user: dict) -> str:
    """Merender logo kecil Piko, status singkat, dan navigasi 4 halaman di sidebar."""
    if "active_page" not in st.session_state or st.session_state["active_page"] not in (
        "dashboard",
        "checkin",
        "insight",
        "history",
    ):
        st.session_state["active_page"] = "dashboard"

    today_str = date.today().strftime("%Y-%m-%d")
    today_log = get_log_by_date(today_str)
    piko_state = get_piko_state(today_log)
    consistency = get_weekly_consistency(logs)

    logo_html = get_piko_image_html(
        "assets/piko_logo.png",
        size=48,
        alt_text="Logo Maskot Piko",
        floating=False,
    )
    star_svg = svg_icon("star_fill", size=17, extra_class="piko-star-twinkle")
    user_name = html.escape(str(current_user.get("name", "Teman Piko")))
    user_handle = html.escape(str(current_user.get("username", "piko")))

    with st.sidebar:
        st.markdown(
            f'<div class="sidebar-brand-card">'
            f'<div class="sidebar-brand-header">'
            f'<div class="sidebar-brand-logo">{logo_html}</div>'
            f'<div>'
            f'<div class="sidebar-brand-title-row">'
            f'<span class="sidebar-brand-title">Piko</span>{star_svg}'
            f"</div>"
            f'<div class="sidebar-brand-sub">Halo, {user_name} (@{user_handle})</div>'
            f"</div>"
            f"</div>"
            f'<div class="sidebar-mini-status">'
            f'<span>Kondisi Piko</span>'
            f'<strong style="color:var(--piko-purple-deep);">{piko_state["status_label"]}</strong>'
            f"</div>"
            f'<div class="sidebar-mini-status" style="border-top:none; margin-top:4px; padding-top:0;">'
            f'<span>Minggu Ini</span>'
            f'<strong>{consistency["score_label"]} · {consistency["badge"]}</strong>'
            f"</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

        st.markdown('<div class="sidebar-nav-label">Menu Halaman</div>', unsafe_allow_html=True)

        nav_items = [
            ("dashboard", "Dashboard Piko"),
            ("checkin", "Quick Check-in"),
            ("insight", "Insight & Grafik"),
            ("history", "Riwayat Log"),
        ]

        for page_key, label in nav_items:
            is_active = st.session_state["active_page"] == page_key
            if st.button(
                label,
                key=f"nav_{page_key}",
                type="primary" if is_active else "secondary",
                width="stretch",
            ):
                if page_key != "checkin":
                    st.session_state["edit_date"] = None
                st.session_state["active_page"] = page_key
                st.rerun()

        if st.button("Cara Pakai", key="tutorial_btn_sidebar", width="stretch"):
            open_tutorial()
        st.caption("Panduan singkat 4 langkah. Tur interaktif ada di tombol Demo Web (pojok kanan bawah).")
        st.markdown("---")
        with st.expander("Pengaturan Data Contoh"):
            st.caption("Muat ulang 10 hari data contoh awal untuk keperluan simulasi dan presentasi.")
            if st.button("Reset 10 Hari Data Contoh", width="stretch"):
                generate_dummy_data()
                st.session_state["edit_date"] = None
                st.session_state["ci_loaded_date"] = None
                st.session_state["confirm_delete_date"] = None
                st.rerun()

        st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
        if st.button("Keluar (Logout)", key="logout_btn_sidebar", width="stretch"):
            st.session_state["current_user"] = None
            st.session_state["active_page"] = "dashboard"
            st.session_state["edit_date"] = None
            st.rerun()

    return st.session_state["active_page"]


def render_footer() -> None:
    """Merender footer lembut dengan logo kecil Piko dan aksen bintang kuning."""
    mini_piko = get_piko_image_html(
        "assets/piko_logo.png",
        size=58,
        alt_text="Ikon Kecil Maskot Piko",
        floating=False,
    )
    star_svg = svg_icon("star_fill", size=15)
    st.markdown(
        f'<div class="piko-footer">'
        f"{mini_piko}"
        f"<span>Kenalan sama Piko! Teman tracking kebiasaan &amp; energi harianmu.</span>"
        f"{star_svg}"
        f"</div>",
        unsafe_allow_html=True,
    )


def render_scroll_to_top(logged_in: bool) -> None:
    """Menyuntikkan tombol melayang 'Kembali ke atas' di pojok kanan bawah saat halaman di-scroll."""
    import json

    inner_js = f"""
(function() {{
  var W = window, D = document;
  var isLoggedIn = {"true" if logged_in else "false"};

  if (!isLoggedIn) {{
    var oldTour = D.getElementById('piko-tour-root');
    if (oldTour) {{ oldTour.remove(); }}
  }}

  var oldStyle = D.getElementById('piko-scroll-top-style');
  if (!oldStyle) {{
    var st = D.createElement('style');
    st.id = 'piko-scroll-top-style';
    st.textContent =
      '#piko-scroll-top-btn {{' +
        'position: fixed; right: 24px; bottom: 24px; z-index: 2147481900;' +
        'width: 48px; height: 48px; border-radius: 50%;' +
        'border: 2px solid #FFFDFB; cursor: pointer;' +
        'background: linear-gradient(135deg, #A062C8 0%, #7B4AA5 100%);' +
        'color: #FFFDFB; display: inline-flex; align-items: center; justify-content: center;' +
        'box-shadow: 0 8px 22px rgba(123, 74, 165, 0.36), inset 0 2px 0 rgba(255, 255, 255, 0.42);' +
        'opacity: 0; pointer-events: none; transform: translateY(14px) scale(0.86);' +
        'transition: opacity 200ms ease, transform 220ms cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 200ms ease, bottom 200ms ease;' +
      '}}' +
      '#piko-scroll-top-btn.is-visible {{' +
        'opacity: 1; pointer-events: auto; transform: translateY(0) scale(1);' +
      '}}' +
      '#piko-scroll-top-btn.is-visible:hover {{' +
        'transform: translateY(-3px) scale(1.07);' +
        'box-shadow: 0 14px 28px rgba(123, 74, 165, 0.46), inset 0 2px 0 rgba(255, 255, 255, 0.52);' +
      '}}' +
      '#piko-scroll-top-btn.is-visible:active {{' +
        'transform: translateY(1px) scale(0.94);' +
      '}}' +
      '#piko-scroll-top-btn:focus-visible {{' +
        'outline: 3px solid #FFD23F; outline-offset: 3px;' +
      '}}';
    D.head.appendChild(st);
  }}

  var btn = D.getElementById('piko-scroll-top-btn');
  if (!btn) {{
    btn = D.createElement('button');
    btn.id = 'piko-scroll-top-btn';
    btn.type = 'button';
    btn.title = 'Kembali ke atas';
    btn.setAttribute('aria-label', 'Kembali ke atas');
    btn.innerHTML =
      '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
      'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M12 19V5"/><path d="m5 12 7-7 7 7"/></svg>';
    D.body.appendChild(btn);
  }}

  function isSidebarEl(el) {{
    return !!(el && el.closest && el.closest('section[data-testid="stSidebar"]'));
  }}

  function findPrimaryScroller() {{
    var bc = D.querySelector('.block-container') || D.querySelector('[data-testid="stMainBlockContainer"]');
    var cur = bc ? bc.parentElement : null;
    while (cur && cur !== D.body && cur !== D.documentElement) {{
      if (!isSidebarEl(cur)) {{
        var oy = W.getComputedStyle(cur).overflowY;
        if ((oy === 'auto' || oy === 'scroll') && cur.scrollHeight > cur.clientHeight + 2) {{
          return cur;
        }}
      }}
      cur = cur.parentElement;
    }}
    return D.querySelector('section[data-testid="stMain"]') || D.scrollingElement || D.documentElement;
  }}

  function scrollToTopNow(smooth) {{
    var scroller = W.__pikoPrimaryScroller || findPrimaryScroller();
    W.__pikoPrimaryScroller = scroller;
    var opts = {{ top: 0, behavior: smooth ? 'smooth' : 'auto' }};
    if (scroller) {{
      try {{ scroller.scrollTo(opts); }} catch (e) {{ scroller.scrollTop = 0; }}
    }}
    if (W.scrollY > 0) {{
      try {{ W.scrollTo(opts); }} catch (e) {{ W.scrollTo(0, 0); }}
    }}
  }}

  var rafPending = false;
  var lastVisible = null;

  function syncButtonPosition() {{
    var hasFab = !!D.querySelector('.pk-tour-fab:not(.is-hidden)');
    btn.style.bottom = hasFab ? '78px' : '24px';
    btn.style.right = hasFab ? '20px' : '24px';
  }}

  function updateVisibilityNow() {{
    rafPending = false;
    var scroller = W.__pikoPrimaryScroller;
    if (!scroller || !D.contains(scroller)) {{
      scroller = findPrimaryScroller();
      W.__pikoPrimaryScroller = scroller;
    }}
    var top = Math.max(W.scrollY || 0, scroller ? (scroller.scrollTop || 0) : 0);
    var tourOpen = !!D.querySelector('.pk-tour-blocker.is-open');
    var shouldShow = !tourOpen && top > 200;
    if (shouldShow !== lastVisible) {{
      lastVisible = shouldShow;
      if (shouldShow) {{
        syncButtonPosition();
        btn.classList.add('is-visible');
      }} else {{
        btn.classList.remove('is-visible');
      }}
    }}
  }}

  function scheduleUpdate(evt) {{
    if (evt && evt.target && evt.target !== D && evt.target !== W && typeof evt.target.scrollTop === 'number') {{
      if (!isSidebarEl(evt.target) && evt.target.scrollHeight > evt.target.clientHeight + 2) {{
        W.__pikoPrimaryScroller = evt.target;
      }}
    }}
    if (!rafPending) {{
      rafPending = true;
      W.requestAnimationFrame(updateVisibilityNow);
    }}
  }}

  btn.onclick = function() {{
    scrollToTopNow(true);
  }};

  W.__pikoScrollTopUpdate = scheduleUpdate;
  if (!W.__pikoScrollTopBound) {{
    W.__pikoScrollTopBound = true;
    var scrollHandler = function(e) {{ if (W.__pikoScrollTopUpdate) {{ W.__pikoScrollTopUpdate(e); }} }};
    D.addEventListener('scroll', scrollHandler, {{ capture: true, passive: true }});
    W.addEventListener('scroll', scrollHandler, {{ passive: true }});
    W.addEventListener('resize', scrollHandler, {{ passive: true }});
  }}

  W.__pikoPrimaryScroller = findPrimaryScroller();
  syncButtonPosition();
  updateVisibilityNow();
}})();
"""
    code = json.dumps(inner_js).replace("</", "<\\/")
    loader = (
        "<script>(function(){"
        "try{var p=window.parent,d=p.document;"
        "var old=d.getElementById('piko-scroll-top-script');if(old){old.remove();}"
        "var s=d.createElement('script');s.id='piko-scroll-top-script';"
        f"s.textContent={code};"
        "d.head.appendChild(s);"
        "}catch(e){console.error('Piko scroll-top gagal dimuat',e);}"
        "})();</script>"
    )
    components.html(loader, height=0)


def main() -> None:
    """Fungsi utama aplikasi Piko."""
    inject_custom_css()
    logs = load_logs()
    current_user = st.session_state.get("current_user")

    target_page = st.query_params.get("page")
    if target_page in ("dashboard", "checkin", "insight", "history"):
        if current_user:
            st.session_state["active_page"] = target_page
            if target_page != "checkin":
                st.session_state["edit_date"] = None
        else:
            st.session_state["post_login_page"] = target_page
            st.session_state["open_auth_on_load"] = True
        st.query_params.clear()

    # Belum login -> tampilkan Landing Page penuh (tanpa sidebar aplikasi)
    if not current_user:
        render_home(logs)
        render_scroll_to_top(logged_in=False)
        return

    # Sudah login -> tampilkan aplikasi utama HeyPiko
    render_tour()
    active_page = render_sidebar(logs, current_user)

    # Tombol Cara Pakai di pojok kanan atas header halaman
    _, header_right = st.columns([5, 1.3])
    with header_right:
        if st.button("Cara Pakai", key="tutorial_btn_top", width="stretch"):
            open_tutorial()

    if active_page == "dashboard":
        render_dashboard(logs)
    elif active_page == "checkin":
        render_checkin(logs)
    elif active_page == "insight":
        render_insight(logs)
    elif active_page == "history":
        render_history(logs)
    else:
        render_dashboard(logs)

    render_footer()
    render_scroll_to_top(logged_in=True)


if __name__ == "__main__":
    main()
