"""Panduan singkat "Cara Pakai" (dialog 4 langkah) untuk pengguna baru."""

from __future__ import annotations

import html
from typing import Dict, List

import streamlit as st

from piko_engine import get_piko_image_html, svg_icon
from ui.components import progress_bar_html

TUTORIAL_STEPS: List[Dict[str, str]] = [
    {
        "icon": "zap",
        "pose": "assets/piko_focused.png",
        "title": "Check-in 30 Detik",
        "text": (
            "Buka menu Quick Check-in. Geser slider tidur dan air minum, pilih olahraga dan waktu kafein, "
            "lalu nilai energi dan fokusmu dari 1 sampai 5. Tekan Simpan, selesai."
        ),
        "tip": "Tanggal yang sudah terisi akan diperbarui, tidak dobel.",
    },
    {
        "icon": "sparkles",
        "pose": "assets/piko_steady.png",
        "title": "Kenali Piko",
        "text": (
            "Wajah dan baterai Piko berubah mengikuti energi dan kebiasaanmu. "
            "Kurang minum, Piko haus. Tidur cukup dan aktif bergerak, Piko makin cerah."
        ),
        "tip": "Piko tidak menghakimi. Ia hanya menyemangati.",
    },
    {
        "icon": "chart",
        "pose": "assets/piko_thinking.png",
        "title": "Cek Insight & Misi",
        "text": (
            "Halaman Insight menampilkan grafik tren energi dan fokus, serta kebiasaan yang paling berpengaruh. "
            "Piko juga memberi satu Misi Piko setiap minggu."
        ),
        "tip": "Insight mulai muncul setelah ada minimal 3 hari catatan.",
    },
    {
        "icon": "history",
        "pose": "assets/piko_cheering.png",
        "title": "Riwayat & Edit",
        "text": (
            "Di halaman Riwayat kamu bisa melihat catatan lama, mengubahnya lewat tombol Edit, "
            "atau menghapusnya lewat tombol Hapus (selalu ada konfirmasi dulu)."
        ),
        "tip": "Lima catatan terbaru tampil lebih dulu. Sisanya lewat Lihat semua.",
    },
]


def _go(delta: int) -> None:
    step = int(st.session_state.get("tut_step", 0)) + delta
    st.session_state["tut_step"] = max(0, min(len(TUTORIAL_STEPS) - 1, step))


@st.dialog("Cara Pakai Piko", width="large")
def show_tutorial() -> None:
    """Dialog panduan 4 langkah. Tombol di dalamnya hanya mengubah langkah (tanpa menutup dialog)."""
    total = len(TUTORIAL_STEPS)
    step_idx = max(0, min(total - 1, int(st.session_state.get("tut_step", 0))))
    step = TUTORIAL_STEPS[step_idx]

    st.markdown(
        progress_bar_html(
            step_idx + 1,
            total,
            f"Langkah {step_idx + 1} dari {total}",
            value_text=f"{step_idx + 1} / {total}",
            sub_text=step["title"],
        ),
        unsafe_allow_html=True,
    )

    mascot = get_piko_image_html(step["pose"], size=130, alt_text=f"Piko menjelaskan: {step['title']}")
    st.markdown(
        f'<div class="pk-tut-card">'
        f'<div class="pk-tut-mascot">{mascot}</div>'
        f'<div class="pk-tut-body">'
        f'<div class="card-kicker">{svg_icon(step["icon"], size=16, color="#7B4AA5")}<span>Langkah {step_idx + 1}</span></div>'
        f'<h3 class="pk-tut-title">{html.escape(step["title"])}</h3>'
        f'<p class="pk-tut-text">{html.escape(step["text"])}</p>'
        f'<div class="pk-tut-tip">{svg_icon("star_fill", size=14)}<span>{html.escape(step["tip"])}</span></div>'
        f"</div></div>",
        unsafe_allow_html=True,
    )

    is_last = step_idx == total - 1
    col_back, col_close, col_next = st.columns([1, 1, 1.4], gap="small")
    with col_back:
        st.button(
            "Kembali",
            key="tut_back",
            use_container_width=True,
            disabled=step_idx == 0,
            on_click=_go,
            args=(-1,),
        )
    with col_close:
        if st.button("Tutup", key="tut_close", use_container_width=True):
            st.session_state["tut_step"] = 0
            st.rerun()
    with col_next:
        if is_last:
            if st.button("Mulai Check-in", key="tut_start", type="primary", use_container_width=True):
                st.session_state["tut_step"] = 0
                st.session_state["edit_date"] = None
                st.session_state["active_page"] = "checkin"
                st.rerun()
        else:
            st.button(
                "Lanjut",
                key="tut_next",
                type="primary",
                use_container_width=True,
                on_click=_go,
                args=(1,),
            )


def open_tutorial() -> None:
    """Mulai dari langkah pertama lalu tampilkan dialog."""
    st.session_state["tut_step"] = 0
    show_tutorial()
