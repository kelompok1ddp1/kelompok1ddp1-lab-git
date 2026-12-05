"""Halaman Quick Daily Check-in (< 30 detik) & Mode Edit Catatan Harian."""

from __future__ import annotations

import html
from datetime import date, datetime, time
from typing import Any, Dict, List

import streamlit as st

from data_manager import VALID_CAFFEINE, get_log_by_date, save_log
from piko_engine import get_piko_image_html, get_piko_state, svg_icon
from ui.components import SLEEP_TARGET, WATER_TARGET, first_sentence, progress_bar_html, water_glasses_html

ENERGY_LABELS = {
    1: "1 — Sangat Redup",
    2: "2 — Agak Lemas",
    3: "3 — Stabil & Hangat",
    4: "4 — Segar & Aktif",
    5: "5 — Super Charged",
}

FOCUS_LABELS = {
    1: "1 — Mudah Buyar",
    2: "2 — Kurang Fokus",
    3: "3 — Cukup Fokus",
    4: "4 — Fokus Lancar",
    5: "5 — Sangat Tajam",
}


def _parse_bedtime(bedtime_str: str) -> time:
    try:
        return datetime.strptime(bedtime_str, "%H:%M").time()
    except ValueError:
        return time(23, 0)


def _sync_widgets_for_date(target_date_str: str) -> None:
    """Memuat nilai default atau data tersimpan ke session_state saat tanggal berubah."""
    existing = get_log_by_date(target_date_str)
    if existing:
        st.session_state["ci_sleep_hours"] = float(existing["sleep_hours"])
        st.session_state["ci_bedtime"] = _parse_bedtime(existing["bedtime"])
        st.session_state["ci_water"] = int(existing["water_glasses"])
        st.session_state["ci_exercise"] = "Ya" if existing["exercise"] else "Tidak"
        st.session_state["ci_ex_minutes"] = max(15, int(existing["exercise_minutes"] or 25))
        st.session_state["ci_caffeine"] = existing["caffeine"]
        st.session_state["ci_energy"] = int(existing["energy"])
        st.session_state["ci_focus"] = int(existing["focus"])
        st.session_state["ci_note"] = existing.get("note", "")
    else:
        st.session_state["ci_sleep_hours"] = 7.0
        st.session_state["ci_bedtime"] = time(23, 0)
        st.session_state["ci_water"] = 6
        st.session_state["ci_exercise"] = "Tidak"
        st.session_state["ci_ex_minutes"] = 25
        st.session_state["ci_caffeine"] = "Pagi"
        st.session_state["ci_energy"] = 3
        st.session_state["ci_focus"] = 3
        st.session_state["ci_note"] = ""

    st.session_state["ci_loaded_date"] = target_date_str


def render_checkin(logs: List[Dict[str, Any]]) -> None:
    """Merender form Quick Daily Check-in dengan dukungan Mode Edit dari halaman Riwayat."""
    today = date.today()
    edit_date_str = st.session_state.get("edit_date")

    # Jika masuk dari tombol Edit di halaman Riwayat, arahkan pemilih tanggal ke tanggal tersebut
    if edit_date_str:
        try:
            target_dt = datetime.strptime(edit_date_str, "%Y-%m-%d").date()
        except ValueError:
            target_dt = today
            st.session_state["edit_date"] = None
    else:
        target_dt = st.session_state.get("ci_date_picker", today)

    # Pastikan input tanggal selalu ter-inisialisasi
    if st.session_state.get("ci_force_sync_date") != edit_date_str:
        st.session_state["ci_date_picker"] = target_dt
        st.session_state["ci_force_sync_date"] = edit_date_str

    is_edit_mode = bool(edit_date_str)
    eyebrow_icon = svg_icon("sparkles", size=14, color="#7B4AA5")

    st.markdown(
        f'<div class="page-header">'
        f'<div class="page-eyebrow">{eyebrow_icon}'
        f'<span>{"Mode Edit Catatan" if is_edit_mode else "Quick Check-in (< 30 Detik)"}</span></div>'
        f'<h1 class="page-title">{"Perbarui Catatan Harianmu" if is_edit_mode else "Ceritakan Harimu ke Piko"}</h1>'
        f'<p class="page-subtitle">Geser seperlunya saja. Piko langsung bereaksi.</p>'
        f"</div>",
        unsafe_allow_html=True,
    )

    # Tampilkan banner selebrasi setelah klik Simpan
    saved_feedback = st.session_state.pop("checkin_saved_feedback", None)
    if saved_feedback:
        celeb_img = get_piko_image_html(
            "assets/piko_celebrate.png",
            size=115,
            alt_text="Maskot Piko melompat gembira setelah check-in tersimpan",
        )
        star_icon = svg_icon("star_fill", size=18)
        new_state = saved_feedback["piko_state"]
        st.markdown(
            f'<div class="celebrate-banner">'
            f'<div class="celebrate-avatar">{celeb_img}</div>'
            f'<div class="celebrate-body">'
            f'<div class="celebrate-title">{star_icon} Catatan tanggal {html.escape(saved_feedback["date"])} berhasil disimpan!</div>'
            f'<p class="celebrate-text">'
            f'Kondisi Piko: <strong>{html.escape(new_state["status_label"])} '
            f'({new_state["battery_percent"]}%)</strong> — {html.escape(first_sentence(new_state["message"]))}'
            f"</p>"
            f"</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
        btn_c1, btn_c2, _ = st.columns([1.25, 1.25, 1.5])
        with btn_c1:
            if st.button("Kembali ke Dashboard Piko", type="primary", use_container_width=True):
                st.session_state["edit_date"] = None
                st.session_state["active_page"] = "dashboard"
                st.rerun()
        with btn_c2:
            if st.button("Lihat Riwayat Log", use_container_width=True):
                st.session_state["edit_date"] = None
                st.session_state["active_page"] = "history"
                st.rerun()
        st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)

    # Banner informasi jika sedang dalam Mode Edit dari Riwayat
    if is_edit_mode:
        b_col1, b_col2 = st.columns([3.2, 1.0])
        with b_col1:
            st.info(f"Kamu sedang mengedit catatan tanggal **{edit_date_str}**. Simpan untuk memperbarui data tanpa duplikat.")
        with b_col2:
            if st.button("Batal Edit", use_container_width=True):
                st.session_state["edit_date"] = None
                st.session_state["ci_force_sync_date"] = None
                st.session_state["ci_date_picker"] = today
                _sync_widgets_for_date(today.strftime("%Y-%m-%d"))
                st.rerun()

    # Pemilih tanggal (otomatis memuat data jika tanggal tersebut sudah pernah diisi)
    top_c1, top_c2 = st.columns([1.2, 2.0], gap="medium")
    with top_c1:
        selected_date: date = st.date_input(
            "Tanggal Check-in",
            max_value=today,
            key="ci_date_picker",
        )
    selected_date_str = selected_date.strftime("%Y-%m-%d")

    if st.session_state.get("ci_loaded_date") != selected_date_str:
        _sync_widgets_for_date(selected_date_str)

    existing_for_selected = get_log_by_date(selected_date_str)
    check_svg = svg_icon("check", size=16, color="#7B4AA5")
    star_svg = svg_icon("star_fill", size=15)

    with top_c2:
        if existing_for_selected:
            st.markdown(
                f'<div class="date-status-pill existing">'
                f'{check_svg} Tanggal <strong>{selected_date_str}</strong> sudah terisi. '
                f'Simpan lagi untuk memperbaruinya.'
                f"</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="date-status-pill fresh">'
                f'{star_svg} Tanggal <strong>{selected_date_str}</strong> belum terisi. Yuk isi!'
                f"</div>",
                unsafe_allow_html=True,
            )

    st.markdown('<div style="height: 8px;"></div>', unsafe_allow_html=True)

    # ================= KARTU INPUT KEBIASAAN & ENERGI =================
    col_left, col_right = st.columns(2, gap="large")

    with col_left:
        # --- Tidur ---
        with st.container(key="ci_sleep_group"):
            st.markdown(
                f'<div class="form-section-title">{svg_icon("moon", size=18, color="#7B4AA5")}<span>Tidur</span></div>',
                unsafe_allow_html=True,
            )
            sleep_hours = st.slider(
                "Berapa jam kamu tidur semalam?",
                min_value=0.0,
                max_value=12.0,
                step=0.5,
                key="ci_sleep_hours",
                help="Perkiraan saja, kelipatan setengah jam.",
            )
            st.markdown(
                progress_bar_html(
                    sleep_hours,
                    SLEEP_TARGET,
                    "Target 7 jam",
                    value_text=f"{sleep_hours:g} / 7 jam",
                    sub_text="Tidur cukup!" if sleep_hours >= SLEEP_TARGET else f"Kurang {SLEEP_TARGET - sleep_hours:g} jam lagi",
                ),
                unsafe_allow_html=True,
            )

        # --- Air minum (dengan visual gelas live) ---
        with st.container(key="ci_water_group"):
            st.markdown(
                f'<div class="form-section-title">{svg_icon("droplet", size=18, color="#7B4AA5")}<span>Air Minum</span></div>',
                unsafe_allow_html=True,
            )
            water_glasses = st.slider(
                "Berapa gelas air yang sudah kamu minum?",
                min_value=0,
                max_value=15,
                step=1,
                key="ci_water",
                help="1 gelas kira-kira 250 ml.",
            )
            # Hanya gelas yang baru bertambah yang dianimasikan (fill naik dari bawah)
            prev_water = st.session_state.get("_ci_water_prev_vis")
            animate_from = 0 if prev_water is None else (int(prev_water) if water_glasses > int(prev_water) else None)
            st.session_state["_ci_water_prev_vis"] = int(water_glasses)
            st.markdown(water_glasses_html(int(water_glasses), WATER_TARGET, animate_from=animate_from), unsafe_allow_html=True)

        # --- Aktivitas ---
        with st.container(key="ci_activity_group"):
            st.markdown(
                f'<div class="form-section-title">{svg_icon("activity", size=18, color="#7B4AA5")}<span>Olahraga & Kafein</span></div>',
                unsafe_allow_html=True,
            )
            ex_choice = st.radio(
                "Sempat olahraga atau gerak aktif hari ini?",
                options=["Tidak", "Ya"],
                horizontal=True,
                key="ci_exercise",
            )
            is_exercise = ex_choice == "Ya"
            if is_exercise:
                exercise_minutes = st.number_input(
                    "Berapa menit?",
                    min_value=5,
                    max_value=360,
                    step=5,
                    key="ci_ex_minutes",
                )
            else:
                exercise_minutes = 0

            caffeine_val = st.selectbox(
                "Kapan terakhir minum kopi atau teh?",
                options=list(VALID_CAFFEINE),
                key="ci_caffeine",
            )

        # --- Detail opsional (disembunyikan dulu) ---
        with st.expander("Tambahan (opsional): jam tidur & catatan"):
            bedtime_val = st.time_input(
                "Jam mulai tidur",
                step=900,
                key="ci_bedtime",
                help="Perkiraan jam kamu mulai tidur semalam.",
            )
            note_val = st.text_area(
                "Catatan singkat",
                placeholder="Contoh: Habis kelas pagi lanjut nugas, lumayan fokus!",
                max_chars=220,
                height=90,
                key="ci_note",
            )

    with col_right:
        with st.container(key="ci_mood_group"):
            st.markdown(
                f'<div class="form-section-title">{svg_icon("zap", size=18, color="#7B4AA5")}<span>Energi & Fokus</span></div>',
                unsafe_allow_html=True,
            )
            energy_val = st.select_slider(
                "Seberapa berenergi kamu hari ini?",
                options=[1, 2, 3, 4, 5],
                format_func=lambda x: ENERGY_LABELS[x],
                key="ci_energy",
            )
            focus_val = st.select_slider(
                "Seberapa fokus kamu hari ini?",
                options=[1, 2, 3, 4, 5],
                format_func=lambda x: FOCUS_LABELS[x],
                key="ci_focus",
            )

        # Live preview kondisi Piko berdasarkan input yang sedang dipilih
        preview_entry = {
            "date": selected_date_str,
            "sleep_hours": float(sleep_hours),
            "bedtime": bedtime_val.strftime("%H:%M"),
            "water_glasses": int(water_glasses),
            "exercise": is_exercise,
            "exercise_minutes": int(exercise_minutes) if is_exercise else 0,
            "caffeine": caffeine_val,
            "energy": int(energy_val),
            "focus": int(focus_val),
            "note": note_val,
        }
        preview_state = get_piko_state(preview_entry)
        preview_img = get_piko_image_html(
            preview_state["image_path"],
            size=110,
            alt_text=f"Pratinjau ekspresi Piko: {preview_state['status_label']}",
        )

        st.markdown(
            f'<div class="live-preview-card piko-tour-preview" style="background:{preview_state["bg_gradient"]}; '
            f'border:2px solid {preview_state["border_color"]};">'
            f'<div class="live-preview-avatar">{preview_img}</div>'
            f'<div class="live-preview-info">'
            f'<div class="live-preview-kicker">Reaksi Piko</div>'
            f'<div class="pk-big-number">{preview_state["battery_percent"]}<small>%</small></div>'
            f'<div class="live-preview-status"><strong>{html.escape(preview_state["status_label"])}</strong> · '
            f'{html.escape(preview_state["context_note"])}</div>'
            f'<div class="live-preview-msg">{html.escape(first_sentence(preview_state["message"]))}</div>'
            f"</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown('<div style="height: 16px;"></div>', unsafe_allow_html=True)

    save_btn_label = (
        f"Simpan Perubahan ({selected_date_str})"
        if existing_for_selected
        else f"Simpan Check-in ({selected_date_str})"
    )
    if st.button(save_btn_label, type="primary", use_container_width=True, key="submit_checkin_btn"):
        try:
            saved_entry = save_log(preview_entry)
            updated_state = get_piko_state(saved_entry)
            st.session_state["edit_date"] = None
            st.session_state["ci_force_sync_date"] = None
            st.session_state["checkin_saved_feedback"] = {
                "date": saved_entry["date"],
                "piko_state": updated_state,
            }
            st.rerun()
        except ValueError as err:
            st.error(f"Ups, ada data yang perlu dicek lagi: {err}")
