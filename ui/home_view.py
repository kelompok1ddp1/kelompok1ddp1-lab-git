"""Halaman Beranda (Homepage / Landing Page) HeyPiko bertema dunia pastel Piko."""

from __future__ import annotations

import html
from typing import Any, Dict, List

import streamlit as st

from piko_engine import get_piko_image_html, svg_icon
from ui.auth_modal import open_auth_modal
from ui.components import compare_bars_html, progress_bar_html, ring_html, water_glasses_html
from ui.tutorial import open_tutorial

ICON_PURPLE = "#7B4AA5"


def _inject_home_css() -> None:
    """CSS khusus halaman Beranda (selaras 100% dengan design tokens Piko di main.py)."""
    st.markdown(
        """
<style>
/* ================= HOMEPAGE HEYPIKO (SEBELUM LOGIN) ================= */
section[data-testid="stSidebar"],
[data-testid="collapsedControl"] {
    display: none !important;
}
.st-key-hp_topbar {
    padding: 12px 22px !important;
    margin-bottom: 22px;
    border-radius: 999px;
    background: rgba(255, 253, 251, 0.90);
    border: 2px solid var(--piko-lavender);
    box-shadow: var(--piko-shadow-soft);
}
.st-key-hp_topbar [data-testid="stMarkdownContainer"] {
    margin-bottom: 0 !important;
}
.st-key-hp_topbar .stButton {
    margin: 0 !important;
}
.hp-nav-brand {
    display: inline-flex;
    align-items: center;
    gap: 10px;
}
.hp-nav-logo {
    width: 40px;
    height: 40px;
    border-radius: 14px;
    background: var(--piko-cream);
    border: 1.5px solid var(--piko-lavender);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 3px;
    box-sizing: border-box;
}
.hp-nav-title {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 1.45rem;
    font-weight: 800;
    color: var(--piko-ink);
    line-height: 1;
}
.hp-nav-pills {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    flex-wrap: wrap;
    width: 100%;
}
.hp-nav-pill {
    padding: 6px 14px;
    border-radius: 999px;
    background: rgba(230, 198, 247, 0.45);
    border: 1px solid rgba(123, 74, 165, 0.18);
    font-size: 0.80rem;
    font-weight: 800;
    color: var(--piko-purple-deep);
}

/* Hero Section */
.hp-hero-wrap {
    position: relative;
    border-radius: 34px;
    padding: 36px 38px;
    margin-bottom: 18px;
    background:
        radial-gradient(circle at 86% 18%, rgba(255, 210, 63, 0.24) 0%, transparent 40%),
        radial-gradient(circle at 12% 88%, rgba(249, 184, 194, 0.34) 0%, transparent 45%),
        linear-gradient(135deg, #FFFDFB 0%, #F5E3FC 52%, #FCE8DE 100%);
    border: 2px solid var(--piko-lavender);
    box-shadow: var(--piko-shadow-hover);
    overflow: hidden;
}
.hp-hero-grid {
    display: grid;
    grid-template-columns: 1.15fr 1fr;
    gap: 32px;
    align-items: center;
}
.hp-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 16px;
    border-radius: 999px;
    background: #FFF6D6;
    border: 1.5px solid #E8BF36;
    color: var(--piko-ink);
    font-size: 0.80rem;
    font-weight: 800;
    margin-bottom: 14px;
}
.hp-hero-title {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 2.75rem;
    font-weight: 800;
    line-height: 1.12;
    color: var(--piko-ink);
    margin: 0 0 14px 0 !important;
}
.hp-hero-highlight {
    display: inline-block;
    color: var(--piko-purple-deep);
    background: rgba(255, 210, 63, 0.45);
    padding: 0 12px 2px 12px;
    border-radius: 14px;
    line-height: 1.1;
}
.hp-hero-desc {
    font-size: 1.02rem;
    font-weight: 600;
    line-height: 1.65;
    color: var(--piko-ink-muted);
    margin: 0 !important;
}

/* Hero Right Visual Stage */
.hp-hero-stage {
    background: rgba(255, 253, 251, 0.82);
    border: 2px solid var(--piko-lavender);
    border-radius: 28px;
    padding: 20px 22px 22px 22px;
    box-shadow: var(--piko-shadow-soft);
}
.hp-stage-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    margin-bottom: 16px;
    padding-bottom: 14px;
    border-bottom: 1.5px dashed rgba(160, 98, 200, 0.28);
}
.hp-stage-status {
    flex: 1 1 auto;
}
.hp-stage-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 999px;
    background: var(--piko-star);
    border: 1.5px solid rgba(123, 74, 165, 0.35);
    font-size: 0.78rem;
    font-weight: 800;
    color: var(--piko-ink);
    margin-bottom: 6px;
}
.hp-stage-quote {
    font-size: 0.88rem;
    font-weight: 700;
    line-height: 1.45;
    color: var(--piko-ink);
    margin: 0 !important;
}
.hp-habit-stack {
    display: flex;
    flex-direction: column;
    gap: 10px;
}
.hp-habit-row {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 14px;
    border-radius: 18px;
    background: #FFFDFB;
    border: 1.5px solid var(--piko-lavender);
    box-shadow: 0 4px 12px rgba(123, 74, 165, 0.06);
}
.hp-habit-ico {
    width: 34px;
    height: 34px;
    border-radius: 12px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 auto;
    border: 1px solid rgba(123, 74, 165, 0.22);
}
.hp-habit-ico.is-water { background: var(--piko-lavender-light); }
.hp-habit-ico.is-sleep { background: #FFF4CE; }
.hp-habit-ico.is-sport { background: #FCE0E6; }
.hp-habit-info {
    flex: 1 1 auto;
    min-width: 0;
}
.hp-habit-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 8px;
    margin-bottom: 5px;
}
.hp-habit-name {
    font-size: 0.86rem;
    font-weight: 800;
    color: var(--piko-ink);
}
.hp-habit-val {
    font-size: 0.78rem;
    font-weight: 800;
    color: var(--piko-purple-deep);
}
.hp-mini-track {
    height: 8px;
    border-radius: 999px;
    background: #F3E5FA;
    overflow: hidden;
}
.hp-mini-fill {
    height: 100%;
    border-radius: 999px;
}
.hp-mini-fill.is-purple { background: linear-gradient(90deg, var(--piko-purple), var(--piko-purple-deep)); }
.hp-mini-fill.is-star { background: linear-gradient(90deg, #FFD23F, #F0B429); }
.hp-mini-fill.is-blush { background: linear-gradient(90deg, #F9B8C2, var(--piko-purple)); }

/* Section Headers */
.hp-sec-head {
    text-align: center;
    max-width: 820px;
    margin: 46px auto 26px auto;
}
.hp-sec-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 24px;
    border-radius: 999px;
    background: linear-gradient(135deg, #F1E1FB 0%, #E6C6F7 100%);
    border: 1.5px solid var(--piko-purple);
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 1.05rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--piko-purple-deep);
    box-shadow: 0 4px 12px rgba(123, 74, 165, 0.10);
    margin-bottom: 14px;
}
.hp-sec-kicker {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 14px;
    border-radius: 999px;
    background: rgba(230, 198, 247, 0.65);
    border: 1px solid var(--piko-lavender);
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--piko-purple-deep);
    margin-bottom: 10px;
}
.hp-sec-title {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 2.05rem !important;
    font-weight: 800;
    line-height: 1.18;
    color: var(--piko-ink);
    margin: 0 0 10px 0 !important;
}
.hp-sec-sub {
    font-size: 0.96rem;
    font-weight: 600;
    line-height: 1.62;
    color: var(--piko-ink-muted);
    text-wrap: balance;
    margin: 0 !important;
}

/* 3-Column Feature & Use-case Cards (Habitica inspired) */
.hp-grid-3 {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 20px;
    margin-bottom: 12px;
}
.hp-card-3 {
    background: var(--piko-surface-card);
    border: 2px solid var(--piko-lavender);
    border-radius: 26px;
    padding: 24px 22px;
    text-align: center;
    box-shadow: var(--piko-shadow-soft);
    display: flex;
    flex-direction: column;
    align-items: center;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.hp-card-3:hover {
    transform: translateY(-4px);
    box-shadow: var(--piko-shadow-hover);
}
.hp-card-3.is-tint-cream { background: linear-gradient(160deg, #FFFDFB 0%, #FCECE2 100%); }
.hp-card-3.is-tint-lav { background: linear-gradient(160deg, #FFFDFB 0%, #F2E1FA 100%); }
.hp-card-3.is-tint-blush { background: linear-gradient(160deg, #FFFDFB 0%, #FCE3E8 100%); border-color: var(--piko-blush); }
.hp-card-art {
    width: 112px;
    height: 112px;
    border-radius: 26px;
    background: rgba(255, 253, 251, 0.85);
    border: 1.5px solid var(--piko-lavender);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 16px;
}
.hp-card-3-title {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 1.24rem;
    font-weight: 800;
    color: var(--piko-ink);
    margin: 0 0 8px 0 !important;
}
.hp-card-3-desc {
    font-size: 0.90rem;
    font-weight: 600;
    line-height: 1.58;
    color: var(--piko-ink-muted);
    margin: 0 !important;
}

/* Alternating Spotlight Rows (Productive inspired) */
.hp-spot-card {
    background: var(--piko-surface-card);
    border: 2px solid var(--piko-lavender);
    border-radius: 30px;
    padding: 28px 30px;
    box-shadow: var(--piko-shadow-soft);
    margin-bottom: 16px;
}
.hp-spot-card.is-blush {
    background: linear-gradient(145deg, #FFFDFB 0%, #FCE4E9 55%, var(--piko-lavender-light) 100%);
    border-color: var(--piko-blush);
}
.hp-spot-card.is-lav {
    background: linear-gradient(145deg, #FFFDFB 0%, #F2E2FA 100%);
}
.hp-spot-title {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 1.65rem;
    font-weight: 800;
    line-height: 1.2;
    color: var(--piko-ink);
    margin: 6px 0 10px 0 !important;
}
.hp-spot-desc {
    font-size: 0.95rem;
    font-weight: 600;
    line-height: 1.65;
    color: var(--piko-ink-muted);
    margin: 0 0 14px 0 !important;
}
.hp-spot-list {
    list-style: none !important;
    margin: 0 0 16px 0 !important;
    padding: 0 !important;
    display: flex;
    flex-direction: column;
    gap: 8px;
}
[data-testid="stMarkdownContainer"] ul.hp-spot-list > li {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 0 !important;
    padding: 0 !important;
    list-style: none !important;
    font-size: 0.89rem;
    font-weight: 700;
    color: var(--piko-ink);
}
.hp-spot-check {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: var(--piko-purple-deep);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 auto;
}
.hp-preview-box {
    background: rgba(255, 253, 251, 0.92);
    border: 1.5px solid var(--piko-lavender);
    border-radius: 24px;
    padding: 20px 22px;
    box-shadow: 0 8px 22px rgba(123, 74, 165, 0.08);
}
.hp-preview-flex {
    display: flex;
    align-items: center;
    gap: 18px;
}
.hp-stat-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    border-radius: 999px;
    background: var(--piko-star);
    color: var(--piko-ink);
    font-size: 0.78rem;
    font-weight: 800;
    border: 1px solid rgba(123, 74, 165, 0.25);
}

/* Bottom CTA Banner */
.hp-cta-banner {
    margin-top: 38px;
    margin-bottom: 18px;
    padding: 30px 34px;
    border-radius: 30px;
    background: linear-gradient(135deg, #FFF7E2 0%, #E6C6F7 55%, #FBEBE0 100%);
    border: 2px solid var(--piko-purple);
    box-shadow: var(--piko-shadow-hover);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
}
.hp-cta-left {
    display: flex;
    align-items: center;
    gap: 22px;
    flex: 1 1 auto;
}
.hp-cta-title {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 1.56rem !important;
    font-weight: 800;
    line-height: 1.22;
    color: var(--piko-ink);
    white-space: nowrap;
    margin: 0 0 6px 0 !important;
}
.hp-cta-sub {
    font-size: 0.94rem;
    font-weight: 600;
    color: var(--piko-ink-muted);
    margin: 0 !important;
}

/* Landing Footer (Habitify inspired, adapted to Piko Deep Plum palette) */
.hp-footer {
    margin-top: 34px;
    border-radius: 28px;
    background: linear-gradient(145deg, #3F1D58 0%, #562A76 100%);
    border: 2px solid rgba(205, 168, 230, 0.45);
    padding: 32px 34px 22px 34px;
    color: #FBEBE0;
    box-shadow: var(--piko-shadow-hover);
}
.hp-footer-grid {
    display: grid;
    grid-template-columns: 1.45fr 1fr 1fr 1.15fr;
    gap: 24px;
    padding-bottom: 22px;
    border-bottom: 1px solid rgba(230, 198, 247, 0.22);
}
.hp-footer-brand {
    display: flex;
    align-items: center;
    justify-content: flex-start;
    gap: 10px;
    margin-bottom: 10px;
}
.hp-footer-brand .piko-illustration-box {
    margin: 0 !important;
    flex: 0 0 auto;
}
.hp-footer-brand-name {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 1.45rem;
    font-weight: 800;
    color: #FFFDFB !important;
}
.hp-footer-tagline {
    font-size: 0.87rem;
    font-weight: 600;
    line-height: 1.55;
    color: #E6C6F7 !important;
    margin: 0 !important;
}
.hp-footer-col-title {
    font-family: 'Baloo 2', 'Nunito', sans-serif;
    font-size: 0.96rem;
    font-weight: 800;
    color: #FFD23F !important;
    margin: 0 0 10px 0 !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.hp-footer-list {
    list-style: none !important;
    margin: 0 !important;
    padding: 0 !important;
    display: flex;
    flex-direction: column;
    gap: 7px;
}
[data-testid="stMarkdownContainer"] ul.hp-footer-list > li {
    margin: 0 !important;
    padding: 0 !important;
    list-style: none !important;
    font-size: 0.85rem;
    font-weight: 600;
    color: #FBEBE0 !important;
}
a.hp-footer-link,
a.hp-footer-link:visited {
    color: #FBEBE0 !important;
    text-decoration: none !important;
    display: inline-block;
    transition: color 0.16s ease, padding-left 0.16s ease;
}
a.hp-footer-link:hover {
    color: #FFD23F !important;
    text-decoration: underline !important;
    padding-left: 3px;
}
.hp-footer-bottom {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding-top: 16px;
    font-size: 0.80rem;
    font-weight: 700;
    color: #E6C6F7 !important;
}
.hp-footer-bottom span {
    color: #E6C6F7 !important;
}

/* Responsif */
@media (max-width: 900px) {
    .hp-hero-grid { grid-template-columns: 1fr; }
    .hp-grid-3 { grid-template-columns: 1fr; }
    .hp-footer-grid { grid-template-columns: repeat(2, 1fr); }
    .hp-cta-banner, .hp-cta-left { flex-direction: column; text-align: center; }
    .hp-cta-title { white-space: normal; font-size: 1.38rem !important; }
    .hp-hero-title { font-size: 2.15rem; }
}
@media (max-width: 600px) {
    .st-key-hp_topbar { border-radius: 24px; }
    .hp-hero-wrap { padding: 24px 20px; }
    .hp-footer-grid { grid-template-columns: 1fr; }
    .hp-preview-flex { flex-direction: column; text-align: center; }
}
</style>
        """,
        unsafe_allow_html=True,
    )


def _go(page: str, mode: str = "login") -> None:
    """Membuka popup Login/Daftar dan menyimpan halaman tujuan setelah berhasil masuk."""
    st.session_state["post_login_page"] = page
    open_auth_modal(default_mode=mode)


def render_home(logs: List[Dict[str, Any]]) -> None:
    """Merender halaman Landing Page (sebelum login) HeyPiko."""
    _inject_home_css()

    logo_sm = get_piko_image_html("assets/piko_logo.png", size=32, alt_text="Logo HeyPiko", floating=False)
    star_sm = svg_icon("star_fill", size=16, extra_class="piko-star-twinkle")
    check_w = svg_icon("check", size=13, color="#FFFDFB")

    # Jika pengguna mengklik link halaman dari footer sebelum login, langsung buka modal masuk
    if st.session_state.pop("open_auth_on_load", False):
        open_auth_modal(default_mode="login")

    # ================= TOP NAVBAR =================
    with st.container(key="hp_topbar"):
        nav_brand_col, nav_pills_col, nav_login_col, nav_reg_col = st.columns(
            [1.6, 2.6, 0.8, 0.8], gap="small", vertical_alignment="center"
        )
        with nav_brand_col:
            st.markdown(
                f'<div class="hp-nav-brand">'
                f'<span class="hp-nav-logo">{logo_sm}</span>'
                f'<span class="hp-nav-title">HeyPiko</span>'
                f"{star_sm}"
                f"</div>",
                unsafe_allow_html=True,
            )
        with nav_pills_col:
            st.markdown(
                '<div class="hp-nav-pills">'
                '<span class="hp-nav-pill">Check-in 30 Detik</span>'
                '<span class="hp-nav-pill">Pola Energi</span>'
                '<span class="hp-nav-pill">Misi Mingguan</span>'
                "</div>",
                unsafe_allow_html=True,
            )
        with nav_login_col:
            if st.button("Masuk", key="hp_nav_login", width="stretch"):
                _go("dashboard", mode="login")
        with nav_reg_col:
            if st.button("Daftar", key="hp_nav_register", type="primary", width="stretch"):
                _go("dashboard", mode="register")

    # ================= HERO SECTION =================
    piko_hero = get_piko_image_html(
        "assets/piko_charged.png",
        size=108,
        alt_text="Maskot Piko berenergi penuh menyapa di halaman utama",
        floating=True,
    )
    ico_drop = svg_icon("droplet", size=17, color=ICON_PURPLE)
    ico_moon = svg_icon("moon", size=17, color=ICON_PURPLE)
    ico_act = svg_icon("activity", size=17, color=ICON_PURPLE)

    st.markdown(
        f'<div class="hp-hero-wrap">'
        f'<div class="hp-hero-grid">'
        f'<div>'
        f'<div class="hp-eyebrow">{svg_icon("star_fill", size=14)}<span>Habit &amp; Energy Companion</span></div>'
        f'<h1 class="hp-hero-title">Jadikan harimu lebih <span class="hp-hero-highlight">berenergi</span> bareng Piko</h1>'
        f'<p class="hp-hero-desc">'
        f"Kenalan sama Piko! Teman tracking kebiasaan &amp; energi harianmu. "
        f"Catat tidur, air putih, olahraga, dan kafein kurang dari 30 detik. "
        f"Piko bantu temukan kebiasaan yang paling bikin bateraimu penuh setiap hari."
        f"</p>"
        f"</div>"
        f'<div class="hp-hero-stage">'
        f'<div class="hp-stage-top">'
        f"<div>{piko_hero}</div>"
        f'<div class="hp-stage-status">'
        f'<span class="hp-stage-badge">{svg_icon("star_fill", size=13)}<span>96% · Super Charged</span></span>'
        f'<p class="hp-stage-quote">“Wih, baterai Piko ikut penuh! Tidur cukup dan minum airmu bikin hari ini super prima.”</p>'
        f"</div>"
        f"</div>"
        f'<div class="hp-habit-stack">'
        f'<div class="hp-habit-row">'
        f'<span class="hp-habit-ico is-water">{ico_drop}</span>'
        f'<div class="hp-habit-info">'
        f'<div class="hp-habit-head"><span class="hp-habit-name">Minum Air Putih</span><span class="hp-habit-val">7 / 8 gelas</span></div>'
        f'<div class="hp-mini-track"><div class="hp-mini-fill is-purple" style="width:88%;"></div></div>'
        f"</div>"
        f"</div>"
        f'<div class="hp-habit-row">'
        f'<span class="hp-habit-ico is-sleep">{ico_moon}</span>'
        f'<div class="hp-habit-info">'
        f'<div class="hp-habit-head"><span class="hp-habit-name">Tidur Berkualitas</span><span class="hp-habit-val">7.5 / 7 jam</span></div>'
        f'<div class="hp-mini-track"><div class="hp-mini-fill is-star" style="width:100%;"></div></div>'
        f"</div>"
        f"</div>"
        f'<div class="hp-habit-row">'
        f'<span class="hp-habit-ico is-sport">{ico_act}</span>'
        f'<div class="hp-habit-info">'
        f'<div class="hp-habit-head"><span class="hp-habit-name">Olahraga Ringan</span><span class="hp-habit-val">30 menit · Aktif</span></div>'
        f'<div class="hp-mini-track"><div class="hp-mini-fill is-blush" style="width:100%;"></div></div>'
        f"</div>"
        f"</div>"
        f"</div>"
        f"</div>"
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    cta1, cta2, cta3 = st.columns([1.25, 1.25, 1.0], gap="medium")
    with cta1:
        if st.button("Mulai Check-in Sekarang", type="primary", width="stretch", key="hp_hero_checkin"):
            _go("checkin")
    with cta2:
        if st.button("Buka Dashboard Piko", width="stretch", key="hp_hero_dashboard"):
            _go("dashboard")
    with cta3:
        if st.button("Cara Pakai", width="stretch", key="hp_hero_tutorial"):
            open_tutorial()

    # ================= SECTION 2: 3 FITUR INTI (Habitica Style) =================
    st.markdown(
        '<div class="hp-sec-head">'
        '<div class="hp-sec-badge">Kenapa HeyPiko?</div>'
        '<h2 class="hp-sec-title">Lacak Kebiasaan Jadi Lebih Seru &amp; Ringan</h2>'
        '<p class="hp-sec-sub">'
        "Bukan sekadar tabel angka yang bikin capek. Piko menerjemahkan kebiasaan harianmu menjadi "
        "ekspresi maskot, baterai energi, dan insight yang langsung bisa kamu pakai."
        "</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    art_focus = get_piko_image_html("assets/piko_focused.png", size=86, alt_text="Piko fokus mencatat", floating=False)
    art_charged = get_piko_image_html("assets/piko_charged.png", size=86, alt_text="Piko berenergi penuh", floating=False)
    art_celeb = get_piko_image_html("assets/piko_celebrate.png", size=86, alt_text="Piko merayakan konsistensi", floating=False)

    st.markdown(
        f'<div class="hp-grid-3">'
        f'<div class="hp-card-3 is-tint-lav">'
        f'<div class="hp-card-art">{art_focus}</div>'
        f'<h3 class="hp-card-3-title">Check-in Cepat<br>&lt; 30 Detik</h3>'
        f'<p class="hp-card-3-desc">Cukup geser slider tidur, gelas air, olahraga, kafein, serta level energi &amp; fokus. Ringkas, anti-duplikat, dan bisa diedit kapan saja.</p>'
        f"</div>"
        f'<div class="hp-card-3 is-tint-cream">'
        f'<div class="hp-card-art">{art_charged}</div>'
        f'<h3 class="hp-card-3-title">Reaksi &amp; Baterai Piko Live</h3>'
        f'<p class="hp-card-3-desc">Wajah dan persentase baterai Piko ikut berubah sesuai kondisimu, mulai dari Super Charged, Steady, Haus, Kafein Sore, hingga Low Battery.</p>'
        f"</div>"
        f'<div class="hp-card-3 is-tint-blush">'
        f'<div class="hp-card-art">{art_celeb}</div>'
        f'<h3 class="hp-card-3-title">Konsistensi Tanpa Tekanan</h3>'
        f'<p class="hp-card-3-desc">Bolong sehari dua hari itu wajar! HeyPiko memakai skor konsistensi 7 hari yang fleksibel dan satu misi kecil paling berdampak tiap minggu.</p>'
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    # ================= SECTION 3: SPOTLIGHT FITUR (Productive Style) =================
    st.markdown(
        '<div class="hp-sec-head">'
        '<div class="hp-sec-badge">Fitur Utama</div>'
        '<h2 class="hp-sec-title">Semua yang Kamu Butuhkan dalam Satu Tempat</h2>'
        '<p class="hp-sec-sub">Dirancang sederhana supaya kamu konsisten, tapi cukup pintar untuk membaca pola energimu.</p>'
        "</div>",
        unsafe_allow_html=True,
    )

    # --- Spotlight 1: Habit Building (Visual Left, Text Right) ---
    piko_sporty = get_piko_image_html("assets/piko_sporty.png", size=92, alt_text="Piko sporty", floating=False)
    sp1_left, sp1_right = st.columns([1.1, 1.0], gap="large")
    with sp1_left:
        st.markdown(
            f'<div class="hp-spot-card is-lav">'
            f'<div class="hp-preview-box">'
            f'<div class="hp-preview-flex" style="margin-bottom:14px;">'
            f"<div>{piko_sporty}</div>"
            f'<div>'
            f'<span class="hp-stat-pill">{svg_icon("activity", size=13, color="#3F1D58")}<span>Aktif Olahraga · 30 mnt</span></span>'
            f'<div style="font-size:0.86rem; font-weight:700; color:var(--piko-ink); margin-top:6px;">Reaksi Piko muncul langsung saat slider digeser!</div>'
            f"</div>"
            f"</div>"
            f"{water_glasses_html(6, 8, animate_from=None, compact=True)}"
            f"</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
    with sp1_right:
        st.markdown(
            f'<div style="padding-top:10px;">'
            f'<div class="hp-sec-kicker">{svg_icon("zap", size=13, color=ICON_PURPLE)}<span>Quick Check-in</span></div>'
            f'<h3 class="hp-spot-title">Bangun kebiasaan baik dengan visual yang menyenangkan</h3>'
            f'<p class="hp-spot-desc">'
            f"Setiap gelas air yang kamu tambah langsung terisi animasi ungu, bar tidur menunjukkan jarak ke target 7 jam, "
            f"dan Piko memberi pratinjau baterai energimu secara real-time sebelum disimpan."
            f"</p>"
            f'<ul class="hp-spot-list">'
            f'<li><span class="hp-spot-check">{check_w}</span><span>Visual gelas air &amp; target tidur interaktif</span></li>'
            f'<li><span class="hp-spot-check">{check_w}</span><span>Mode edit tanggal otomatis tanpa data ganda</span></li>'
            f'<li><span class="hp-spot-check">{check_w}</span><span>Catatan opsional &amp; jam tidur tersedia kapan saja</span></li>'
            f"</ul>"
            f"</div>",
            unsafe_allow_html=True,
        )
        if st.button("Coba Quick Check-in", key="hp_spot_checkin", width="stretch"):
            _go("checkin")

    st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)

    # --- Spotlight 2: Statistics & Insight (Text Left, Visual Right) ---
    piko_think = get_piko_image_html("assets/piko_thinking.png", size=88, alt_text="Piko menganalisis pola", floating=False)
    sp2_left, sp2_right = st.columns([1.0, 1.1], gap="large")
    with sp2_left:
        st.markdown(
            f'<div style="padding-top:10px;">'
            f'<div class="hp-sec-kicker">{svg_icon("chart", size=13, color=ICON_PURPLE)}<span>Insight &amp; Grafik</span></div>'
            f'<h3 class="hp-spot-title">Pahami pola energimu lewat statistik yang mudah dibaca</h3>'
            f'<p class="hp-spot-desc">'
            f"Setelah minimal 3 hari check-in, mesin analitik Piko otomatis membandingkan rata-rata energimu "
            f"di hari dengan kebiasaan baik vs kurang, lengkap dengan grafik tren interaktif 7 &amp; 14 hari."
            f"</p>"
            f'<ul class="hp-spot-list">'
            f'<li><span class="hp-spot-check">{check_w}</span><span>Peringkat 4 kebiasaan berdasarkan dampak energi (%)</span></li>'
            f'<li><span class="hp-spot-check">{check_w}</span><span>Grafik Plotly interaktif Energi, Fokus, &amp; kebiasaan</span></li>'
            f'<li><span class="hp-spot-check">{check_w}</span><span>Ringkasan bahasa santai yang gampang dipahami</span></li>'
            f"</ul>"
            f"</div>",
            unsafe_allow_html=True,
        )
        if st.button("Lihat Insight & Grafik", key="hp_spot_insight", width="stretch"):
            _go("insight")
    with sp2_right:
        st.markdown(
            f'<div class="hp-spot-card">'
            f'<div class="hp-preview-box">'
            f'<div class="hp-preview-flex" style="justify-content:space-between; margin-bottom:14px;">'
            f'<div style="display:flex; align-items:center; gap:12px;">'
            f"{piko_think}"
            f'<div>'
            f'<span class="hp-stat-pill">+109% Energi</span>'
            f'<div style="font-family:\'Baloo 2\',sans-serif; font-size:1.05rem; font-weight:800; color:var(--piko-ink); margin-top:4px;">Tidur Cukup ≥ 7 Jam</div>'
            f"</div>"
            f"</div>"
            f'{ring_html(84, 100, "84%", "Baterai", size=88, stroke=10)}'
            f"</div>"
            f'{compare_bars_html("Tidur ≥ 7 jam", 4.6, "Tidur < 7 jam", 2.2)}'
            f"</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)

    # --- Spotlight 3: Weekly Missions / Challenges (Visual Left, Text Right) ---
    piko_cheer = get_piko_image_html("assets/piko_cheering.png", size=96, alt_text="Piko memberi semangat misi", floating=False)
    sp3_left, sp3_right = st.columns([1.1, 1.0], gap="large")
    with sp3_left:
        st.markdown(
            f'<div class="hp-spot-card is-blush">'
            f'<div class="hp-preview-box">'
            f'<div class="hp-preview-flex" style="margin-bottom:12px;">'
            f"<div>{piko_cheer}</div>"
            f'<div>'
            f'<div class="card-kicker">{svg_icon("target", size=14, color=ICON_PURPLE)}<span>Misi Piko Minggu Ini</span></div>'
            f'<div style="font-family:\'Baloo 2\',sans-serif; font-size:1.3rem; font-weight:800; color:var(--piko-ink);">Misi Hidrasi Segar</div>'
            f'<div style="font-size:0.84rem; font-weight:700; color:var(--piko-ink-muted);">Minum minimal 6–8 gelas air putih di 5 hari minggu ini</div>'
            f"</div>"
            f"</div>"
            f'{progress_bar_html(4, 5, "Progres misi", value_text="4/5 hari minum ≥ 6 gelas", sub_text="80% dari target · tinggal 1 hari lagi!")}'
            f"</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
    with sp3_right:
        st.markdown(
            f'<div style="padding-top:10px;">'
            f'<div class="hp-sec-kicker">{svg_icon("target", size=13, color=ICON_PURPLE)}<span>Misi Mingguan</span></div>'
            f'<h3 class="hp-spot-title">Satu tantangan kecil yang paling berdampak setiap minggu</h3>'
            f'<p class="hp-spot-desc">'
            f"Gak perlu mengubah semuanya sekaligus. Piko memilih satu kebiasaan terlemah yang korelasinya paling besar "
            f"ke energimu, lalu menemanimu mencapainya selangkah demi selangkah."
            f"</p>"
            f'<ul class="hp-spot-list">'
            f'<li><span class="hp-spot-check">{check_w}</span><span>Rekomendasi otomatis berbasis data 7 hari terakhir</span></li>'
            f'<li><span class="hp-spot-check">{check_w}</span><span>Progres jelas tanpa rasa bersalah saat bolong</span></li>'
            f'<li><span class="hp-spot-check">{check_w}</span><span>Arsip riwayat lengkap dengan fitur Edit &amp; Hapus</span></li>'
            f"</ul>"
            f"</div>",
            unsafe_allow_html=True,
        )
        if st.button("Lihat Misi di Dashboard", key="hp_spot_dash", width="stretch"):
            _go("dashboard")

    # ================= SECTION 4: USE CASES (Habitica "Players Use..." Style) =================
    st.markdown(
        '<div class="hp-sec-head" style="margin-top:64px; margin-bottom:16px;">'
        '<h2 class="hp-sec-title" style="margin-bottom:0 !important;">Gunakan HeyPiko untuk Meningkatkan...</h2>'
        "</div>",
        unsafe_allow_html=True,
    )

    uc_thirsty = get_piko_image_html("assets/piko_thirsty.png", size=84, alt_text="Piko mengingatkan minum air", floating=False)
    uc_steady = get_piko_image_html("assets/piko_steady.png", size=84, alt_text="Piko fokus kuliah dan kerja", floating=False)
    uc_sleepy = get_piko_image_html("assets/piko_sleepy.png", size=84, alt_text="Piko beristirahat", floating=False)

    st.markdown(
        f'<div class="hp-grid-3">'
        f'<div class="hp-card-3 is-tint-cream">'
        f'<div class="hp-card-art">{uc_thirsty}</div>'
        f'<h3 class="hp-card-3-title">Kesehatan &amp; Hidrasi</h3>'
        f'<p class="hp-card-3-desc">Sering lupa minum air atau malas gerak pas lagi sibuk? Visual gelas air dan target gerak ringan Piko bantu jaga badan tetap segar.</p>'
        f"</div>"
        f'<div class="hp-card-3 is-tint-lav">'
        f'<div class="hp-card-art">{uc_steady}</div>'
        f'<h3 class="hp-card-3-title">Kuliah &amp; Produktivitas</h3>'
        f'<p class="hp-card-3-desc">Lihat langsung efek jam tidur dan kopi sore terhadap fokus harianmu, biar jadwal kelas, rapat, dan nugas makin terkendali.</p>'
        f"</div>"
        f'<div class="hp-card-3 is-tint-blush">'
        f'<div class="hp-card-art">{uc_sleepy}</div>'
        f'<h3 class="hp-card-3-title">Self-Care &amp; Istirahat</h3>'
        f'<p class="hp-card-3-desc">Energi turun itu manusiawi. Piko hadir menyemangati pelan-pelan dan mengingatkan kapan waktunya berhenti sejenak untuk pulih.</p>'
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    # ================= SECTION 5: BOTTOM CTA BANNER =================
    piko_wave = get_piko_image_html("assets/piko_waiting.png", size=104, alt_text="Piko melambai menyapa", floating=True)
    st.markdown(
        f'<div class="hp-cta-banner">'
        f'<div class="hp-cta-left">'
        f"<div>{piko_wave}</div>"
        f'<div>'
        f'<h2 class="hp-cta-title">Siap kenalan sama pola energimu sendiri?</h2>'
        f'<p class="hp-cta-sub">Mulai check-in pertamamu hari ini atau jelajahi dashboard dengan 10 hari data contoh siap pakai.</p>'
        f"</div>"
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    b1, b2, _ = st.columns([1.25, 1.25, 1.2], gap="medium")
    with b1:
        if st.button("Mulai Check-in Hari Ini", type="primary", width="stretch", key="hp_bottom_checkin"):
            _go("checkin")
    with b2:
        if st.button("Jelajahi Dashboard", width="stretch", key="hp_bottom_dashboard"):
            _go("dashboard")

    # ================= SECTION 6: MULTI-COLUMN FOOTER (Habitify Style) =================
    footer_logo = get_piko_image_html("assets/piko_logo.png", size=44, alt_text="Logo HeyPiko", floating=False)
    st.markdown(
        f'<div class="hp-footer">'
        f'<div class="hp-footer-grid">'
        f'<div>'
        f'<div class="hp-footer-brand">{footer_logo}<span class="hp-footer-brand-name">HeyPiko</span>{svg_icon("star_fill", size=16)}</div>'
        f'<p class="hp-footer-tagline">Kenalan sama Piko! Teman tracking kebiasaan &amp; energi harianmu yang santai, visual, dan suportif.</p>'
        f"</div>"
        f'<div>'
        f'<div class="hp-footer-col-title">Halaman</div>'
        f'<ul class="hp-footer-list">'
        f'<li><a class="hp-footer-link" href="?page=dashboard" target="_self">Dashboard Piko</a></li>'
        f'<li><a class="hp-footer-link" href="?page=checkin" target="_self">Quick Check-in</a></li>'
        f'<li><a class="hp-footer-link" href="?page=insight" target="_self">Insight &amp; Grafik</a></li>'
        f'<li><a class="hp-footer-link" href="?page=history" target="_self">Riwayat Log</a></li>'
        f"</ul>"
        f"</div>"
        f'<div>'
        f'<div class="hp-footer-col-title">Kebiasaan</div>'
        f'<ul class="hp-footer-list">'
        f"<li>Durasi &amp; Jam Tidur</li>"
        f"<li>Asupan Air Putih</li>"
        f"<li>Olahraga Harian</li>"
        f"<li>Kafein, Energi &amp; Fokus</li>"
        f"</ul>"
        f"</div>"
        f'<div>'
        f'<div class="hp-footer-col-title">Kelompok 1</div>'
        f'<ul class="hp-footer-list">'
        f"<li>Anyakarina</li>"
        f"<li>Aurelia Oktavani Wijayanto</li>"
        f"<li>Grivinie Gwynneth Agustin</li>"
        f"<li>Asdos: Kalfin</li>"
        f"</ul>"
        f"</div>"
        f"</div>"
        f'<div class="hp-footer-bottom">'
        f"<span>© 2026 HeyPiko · DDP 1 - G Kelompok 1</span>"
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )
