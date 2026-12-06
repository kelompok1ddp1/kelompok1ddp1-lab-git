"""Halaman Dashboard Piko: 3 blok utama (Piko, Hari Ini, Minggu Ini) dengan progressive disclosure."""

from __future__ import annotations

import html
from datetime import date
from typing import Any, Dict, List

import streamlit as st

from analytics import get_weekly_consistency, get_weekly_mission
from data_manager import get_log_by_date
from piko_engine import get_piko_image_html, get_piko_state, svg_icon
from ui.components import (
    SLEEP_TARGET,
    WATER_TARGET,
    first_sentence,
    progress_bar_html,
    ring_html,
    water_glasses_html,
    week_checklist_html,
)

INDONESIAN_MONTHS = [
    "",
    "Januari",
    "Februari",
    "Maret",
    "April",
    "Mei",
    "Juni",
    "Juli",
    "Agustus",
    "September",
    "Oktober",
    "November",
    "Desember",
]
INDONESIAN_DAYS_FULL = [
    "Senin",
    "Selasa",
    "Rabu",
    "Kamis",
    "Jumat",
    "Sabtu",
    "Minggu",
]

ICON_COLOR = "#7B4AA5"


def _format_tanggal_indo(d: date) -> str:
    day_name = INDONESIAN_DAYS_FULL[d.weekday()]
    month_name = INDONESIAN_MONTHS[d.month]
    return f"{day_name}, {d.day} {month_name} {d.year}"


def _section_heading(icon: str, text: str) -> None:
    icon_html = svg_icon(icon, size=19, color=ICON_COLOR) if icon else ""
    st.markdown(
        f'<h3 class="section-heading">{icon_html}<span>{html.escape(text)}</span></h3>',
        unsafe_allow_html=True,
    )


def render_dashboard(logs: List[Dict[str, Any]]) -> None:
    """Merender halaman utama Dashboard Piko."""
    today = date.today()
    today_str = today.strftime("%Y-%m-%d")
    today_log = get_log_by_date(today_str)
    piko_state = get_piko_state(today_log)
    consistency = get_weekly_consistency(logs)
    mission = get_weekly_mission(logs)

    current_user = st.session_state.get("current_user") or {}
    user_name = str(current_user.get("name", "")).strip()
    greeting = f"Halo, {html.escape(user_name)}! Apa kabar energimu hari ini?" if user_name else "Halo! Apa kabar energimu hari ini?"

    st.markdown(
        f'<div class="page-header">'
        f'<div class="page-eyebrow">{svg_icon("calendar", size=14, color=ICON_COLOR)}<span>{_format_tanggal_indo(today)}</span></div>'
        f'<h1 class="page-title">{greeting}</h1>'
        f"</div>",
        unsafe_allow_html=True,
    )

    # ================= BLOK 1: PIKO (fokus utama) =================
    piko_img_html = get_piko_image_html(
        piko_state["image_path"],
        size=170,
        alt_text=f"Maskot Piko dalam kondisi {piko_state['status_label']}",
        floating=True,
    )
    if today_log:
        battery_ring = ring_html(
            piko_state["battery_percent"],
            100,
            f"{piko_state['battery_percent']}%",
            "Baterai Piko",
            size=112,
            stroke=12,
        )
    else:
        battery_ring = ring_html(0, 100, "?", "Belum check-in", size=112, stroke=12, aria_extra="Baterai belum terukur")

    hero_html = (
        f'<div class="piko-hero-card piko-tour-hero" style="background:{piko_state["bg_gradient"]}; '
        f'border: 2px solid {piko_state["border_color"]};">'
        f'<div class="piko-hero-deco-top">{svg_icon("star_fill", size=22, extra_class="piko-star-twinkle")}</div>'
        f'<div class="piko-hero-grid">'
        f'<div class="piko-hero-avatar">{piko_img_html}</div>'
        f'<div class="piko-hero-content">'
        f'<span class="piko-status-pill" style="background:{piko_state["badge_bg"]}; color:{piko_state["badge_text"]};">'
        f'{svg_icon("star_fill", size=14)}<span>{html.escape(piko_state["status_label"])}</span></span>'
        f'<p class="piko-hero-message">{html.escape(first_sentence(piko_state["message"]))}</p>'
        f'<span class="piko-context-pill">{html.escape(piko_state["context_note"])}</span>'
        f"</div>"
        f'<div class="piko-hero-ring">{battery_ring}</div>'
        f"</div>"
        f"</div>"
    )
    st.markdown(hero_html, unsafe_allow_html=True)

    cta_col1, cta_col2, _ = st.columns([1.35, 1.2, 1.45])
    with cta_col1:
        cta_text = "Perbarui Check-in Hari Ini" if today_log else "Check-in Hari Ini"
        if st.button(cta_text, type="primary", width="stretch", key="hero_cta_checkin"):
            st.session_state["edit_date"] = today_str if today_log else None
            st.session_state["active_page"] = "checkin"
            st.rerun()
    with cta_col2:
        if st.button("Lihat Pola Energi", width="stretch", key="hero_cta_insight"):
            st.session_state["active_page"] = "insight"
            st.rerun()

    with st.expander("Pesan lengkap dari Piko"):
        st.markdown(
            f'<p class="pk-detail-text">{html.escape(piko_state["message"])}</p>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="pk-section-gap"></div>', unsafe_allow_html=True)

    # ================= BLOK 2: HARI INI =================
    _section_heading("", "Hari Ini")

    if today_log:
        water = int(today_log["water_glasses"])
        sleep = float(today_log["sleep_hours"])
        sleep_sub = (
            "Tidur cukup, mantap!"
            if sleep >= SLEEP_TARGET
            else f"Kurang {_fmt(SLEEP_TARGET - sleep)} jam dari target"
        )
        today_html = (
            f'<div class="soft-card piko-tour-today">'
            f'<div class="pk-today-grid">'
            f'<div class="pk-today-main">'
            f'<div class="card-kicker">{svg_icon("droplet", size=15, color=ICON_COLOR)}<span>Air Minum</span></div>'
            f"{water_glasses_html(water, WATER_TARGET)}"
            f'<div class="pk-gap-sm"></div>'
            f'<div class="card-kicker">{svg_icon("moon", size=15, color=ICON_COLOR)}<span>Tidur Semalam</span></div>'
            f'{progress_bar_html(sleep, SLEEP_TARGET, "Target 7 jam", value_text=f"{_fmt(sleep)} / 7 jam", sub_text=sleep_sub)}'
            f"</div>"
            f'<div class="pk-today-rings">'
            f'{ring_html(today_log["energy"], 5, f"{today_log["energy"]}/5", "Energi", size=88, stroke=9)}'
            f'{ring_html(today_log["focus"], 5, f"{today_log["focus"]}/5", "Fokus", size=88, stroke=9)}'
            f"</div>"
            f"</div>"
            f"</div>"
        )
        st.markdown(today_html, unsafe_allow_html=True)

        with st.expander("Lihat detail hari ini"):
            ex_text = f"Ya, {today_log['exercise_minutes']} menit" if today_log["exercise"] else "Tidak / istirahat"
            note_text = today_log.get("note", "").strip() or "Tidak ada catatan."
            st.markdown(
                f'<dl class="pk-detail-list">'
                f"<div><dt>Mulai tidur</dt><dd>Pukul {html.escape(today_log['bedtime'])}</dd></div>"
                f"<div><dt>Olahraga</dt><dd>{html.escape(ex_text)}</dd></div>"
                f"<div><dt>Kafein terakhir</dt><dd>{html.escape(today_log['caffeine'])}</dd></div>"
                f"<div><dt>Catatan</dt><dd>{html.escape(note_text)}</dd></div>"
                f"</dl>",
                unsafe_allow_html=True,
            )
    else:
        latest_hint = ""
        if logs:
            last = logs[0]
            latest_hint = (
                f"Catatan terakhir ({last['date']}): tidur {last['sleep_hours']} jam, "
                f"{last['water_glasses']} gelas air, energi {last['energy']}/5."
            )
        hint_html = f'<div class="empty-today-hint">{html.escape(latest_hint)}</div>' if latest_hint else ""
        st.markdown(
            f'<div class="empty-today-card piko-tour-today">'
            f'<div class="empty-today-title">Belum ada catatan hari ini</div>'
            f'<p class="empty-today-desc">Klik <strong>Check-in Hari Ini</strong> di atas. Cukup geser beberapa slider, kurang dari 30 detik.</p>'
            f"{water_glasses_html(0, WATER_TARGET, animate_from=None, compact=True)}"
            f"{hint_html}"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown('<div class="pk-section-gap"></div>', unsafe_allow_html=True)

    # ================= BLOK 3: MINGGU INI =================
    _section_heading("calendar", "Minggu Ini")
    col_cons, col_mission = st.columns(2, gap="medium")

    with col_cons:
        st.markdown(
            f'<div class="soft-card piko-tour-streak">'
            f'<div class="card-top-between">'
            f'<div class="pk-stat-inline">'
            f'<div class="pk-big-number">{consistency["filled_days"]}<small>/7</small></div>'
            f'<div class="pk-stat-label">hari check-in</div>'
            f"</div>"
            f'<span class="cons-badge" style="background:{consistency["badge_bg"]}; color:{consistency["badge_text_color"]};">'
            f'{svg_icon("star_fill", size=14)}<span>{html.escape(consistency["badge"])}</span></span>'
            f"</div>"
            f'{week_checklist_html(consistency["days_status"])}'
            f"</div>",
            unsafe_allow_html=True,
        )
        with st.expander("Lihat detail konsistensi"):
            st.markdown(
                f'<div class="pk-detail-row">'
                f'{get_piko_image_html(consistency["mascot_image"], size=72, alt_text="Maskot Piko menyemangati konsistensimu", floating=False)}'
                f'<p class="pk-detail-text">{html.escape(consistency["support_message"])} '
                f'Skor minggu ini: {consistency["percentage"]}%.</p>'
                f"</div>",
                unsafe_allow_html=True,
            )

    with col_mission:
        st.markdown(
            f'<div class="soft-card mission-mini-card piko-tour-mission">'
            f"<div>"
            f'<div class="card-kicker">{svg_icon("target", size=15, color=ICON_COLOR)}<span>Misi Piko</span></div>'
            f'<h3 class="mission-mini-title">{html.escape(mission["title"])}</h3>'
            f"</div>"
            f'{progress_bar_html(mission["progress_pct"], 100, "Progres misi", value_text=mission["current_stat"], pct_override=mission["progress_pct"] / 100)}'
            f"</div>",
            unsafe_allow_html=True,
        )
        with st.expander("Lihat detail misi"):
            st.markdown(
                f'<div class="pk-detail-row">'
                f'{get_piko_image_html(mission["image_path"], size=72, alt_text="Maskot Piko menyemangati misi minggu ini", floating=False)}'
                f'<div><p class="pk-detail-text"><strong>Target:</strong> {html.escape(mission["target"])}</p>'
                f'<p class="pk-detail-text">{html.escape(mission["reason"])}</p></div>'
                f"</div>",
                unsafe_allow_html=True,
            )


def _fmt(value: float) -> str:
    return f"{value:g}"
