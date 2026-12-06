"""Halaman Riwayat Log: Daftar & tabel riwayat check-in rapi dengan fitur Edit dan Hapus."""

from __future__ import annotations

import html
from datetime import datetime
from typing import Any, Dict, List

import pandas as pd
import streamlit as st

from data_manager import delete_log
from piko_engine import get_piko_state, svg_icon
from ui.components import stat_html

VISIBLE_DEFAULT = 5

INDONESIAN_DAYS_FULL = [
    "Senin",
    "Selasa",
    "Rabu",
    "Kamis",
    "Jumat",
    "Sabtu",
    "Minggu",
]

INDONESIAN_MONTHS_SHORT = [
    "",
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "Mei",
    "Jun",
    "Jul",
    "Agu",
    "Sep",
    "Okt",
    "Nov",
    "Des",
]


def _pretty_date(date_str: str) -> str:
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return f"{INDONESIAN_DAYS_FULL[dt.weekday()]}, {dt.day} {INDONESIAN_MONTHS_SHORT[dt.month]} {dt.year}"
    except ValueError:
        return date_str


def render_history(logs: List[Dict[str, Any]]) -> None:
    """Merender halaman Riwayat Log lengkap dengan ringkasan, tabel, tombol Edit, dan Hapus."""
    hist_icon = svg_icon("history", size=14, color="#7B4AA5")
    st.markdown(
        f'<div class="page-header">'
        f'<div class="page-eyebrow">{hist_icon}<span>Arsip Perjalananmu</span></div>'
        f'<h1 class="page-title">Riwayat Check-in Piko</h1>'
        f'<p class="page-subtitle">Lihat, perbaiki, atau hapus catatan harianmu.</p>'
        f"</div>",
        unsafe_allow_html=True,
    )

    toast_msg = st.session_state.pop("history_deleted_notice", None)
    if toast_msg:
        st.success(toast_msg)

    if not logs:
        st.info("Belum ada riwayat catatan. Yuk mulai isi check-in harianmu bareng Piko!")
        return

    # Statistik ringkas seluruh riwayat
    total_logs = len(logs)
    avg_sleep = sum(float(x["sleep_hours"]) for x in logs) / total_logs
    avg_water = sum(int(x["water_glasses"]) for x in logs) / total_logs
    avg_energy = sum(int(x["energy"]) for x in logs) / total_logs

    st.markdown(
        f'<div class="pk-stat-row">'
        f'{stat_html(f"{total_logs} hari", "Total tercatat", "calendar")}'
        f'{stat_html(f"{avg_sleep:.1f} jam", "Rata-rata tidur", "moon")}'
        f'{stat_html(f"{avg_water:.1f} gelas", "Rata-rata air", "droplet")}'
        f'{stat_html(f"{avg_energy:.1f} / 5", "Rata-rata energi", "zap")}'
        f"</div>",
        unsafe_allow_html=True,
    )

    # Ekspander tabel ringkas untuk ikhtisar cepat dalam bentuk tabel
    with st.expander("Lihat tabel lengkap", expanded=False):
        table_rows = []
        for item in logs:
            table_rows.append(
                {
                    "Tanggal": item["date"],
                    "Tidur (Jam)": item["sleep_hours"],
                    "Jam Tidur": item["bedtime"],
                    "Air (Gelas)": item["water_glasses"],
                    "Olahraga": f"Ya ({item['exercise_minutes']} mnt)" if item["exercise"] else "Tidak",
                    "Kafein": item["caffeine"],
                    "Energi": f"{item['energy']}/5",
                    "Fokus": f"{item['focus']}/5",
                    "Catatan": item.get("note", "") or "-",
                }
            )
        st.dataframe(pd.DataFrame(table_rows), width="stretch", hide_index=True)

    sec_svg = svg_icon("history", size=19, color="#7B4AA5")
    st.markdown(
        f'<h3 class="section-heading" style="margin-top:12px;">{sec_svg}<span>Catatan Terbaru</span></h3>',
        unsafe_allow_html=True,
    )

    confirm_target = st.session_state.get("confirm_delete_date")

    chip_moon = svg_icon("moon", size=13, color="#7B4AA5")
    chip_drop = svg_icon("droplet", size=13, color="#7B4AA5")
    chip_act = svg_icon("activity", size=13, color="#7B4AA5")
    chip_cof = svg_icon("coffee", size=13, color="#7B4AA5")
    chip_zap = svg_icon("zap", size=13, color="#7B4AA5")

    show_all = st.session_state.get("history_show_all", False)
    visible_logs = logs if show_all else logs[:VISIBLE_DEFAULT]

    for entry in visible_logs:
        d_str = entry["date"]
        state = get_piko_state(entry)
        ex_text = f"{entry['exercise_minutes']} mnt" if entry["exercise"] else "Istirahat"
        note_str = entry.get("note", "").strip()
        note_html = (
            f'<div class="history-note">“{html.escape(note_str)}”</div>'
            if note_str
            else '<div class="history-note muted">Tanpa catatan tambahan.</div>'
        )

        row_col_card, row_col_actions = st.columns([4.2, 1.15], gap="small")

        with row_col_card:
            st.markdown(
                f'<div class="history-card" style="border-left: 6px solid {state["theme_color"]};">'
                f'<div class="history-top-row">'
                f'<div class="history-date-title">{html.escape(_pretty_date(d_str))} '
                f'<span class="history-iso-date">({html.escape(d_str)})</span></div>'
                f'<span class="piko-status-pill" style="background:{state["badge_bg"]}; color:{state["badge_text"]};">'
                f'{html.escape(state["status_label"])} · {state["battery_percent"]}%</span>'
                f"</div>"
                f'<div class="history-chips-row">'
                f'<span class="habit-chip">{chip_moon}<span>{entry["sleep_hours"]} jam</span></span>'
                f'<span class="habit-chip">{chip_drop}<span>{entry["water_glasses"]} gelas</span></span>'
                f'<span class="habit-chip">{chip_act}<span>{ex_text}</span></span>'
                f'<span class="habit-chip">{chip_cof}<span>Kafein: {html.escape(entry["caffeine"])}</span></span>'
                f'<span class="habit-chip highlight">{chip_zap}<span>Energi {entry["energy"]}/5 · Fokus {entry["focus"]}/5</span></span>'
                f"</div>"
                f"{note_html}"
                f"</div>",
                unsafe_allow_html=True,
            )

        with row_col_actions:
            st.markdown('<div style="height: 8px;"></div>', unsafe_allow_html=True)
            if st.button("Edit", key=f"edit_{d_str}", width="stretch"):
                st.session_state["edit_date"] = d_str
                st.session_state["ci_loaded_date"] = None
                st.session_state["ci_force_sync_date"] = None
                st.session_state["confirm_delete_date"] = None
                st.session_state["active_page"] = "checkin"
                st.rerun()

            if confirm_target != d_str:
                if st.button("Hapus", key=f"del_{d_str}", width="stretch"):
                    st.session_state["confirm_delete_date"] = d_str
                    st.rerun()

        # Konfirmasi singkat sebelum benar-benar menghapus
        if confirm_target == d_str:
            c_msg, c_yes, c_no = st.columns([2.8, 1.0, 1.0], gap="small")
            with c_msg:
                st.warning(f"Yakin ingin menghapus catatan tanggal **{d_str}**?")
            with c_yes:
                if st.button("Ya, Hapus", key=f"yes_del_{d_str}", type="primary", width="stretch"):
                    delete_log(d_str)
                    st.session_state["confirm_delete_date"] = None
                    st.session_state["history_deleted_notice"] = (
                        f"Catatan tanggal {d_str} telah dihapus."
                    )
                    st.rerun()
            with c_no:
                if st.button("Batal", key=f"cancel_del_{d_str}", width="stretch"):
                    st.session_state["confirm_delete_date"] = None
                    st.rerun()

    if len(logs) > VISIBLE_DEFAULT:
        _, mid, _ = st.columns([1, 1.4, 1])
        with mid:
            if show_all:
                if st.button("Tampilkan lebih sedikit", width="stretch", key="history_less"):
                    st.session_state["history_show_all"] = False
                    st.rerun()
            else:
                if st.button(f"Lihat semua ({len(logs)} catatan)", width="stretch", key="history_more"):
                    st.session_state["history_show_all"] = True
                    st.rerun()
