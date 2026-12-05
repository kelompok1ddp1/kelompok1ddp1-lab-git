"""Guided tour "Demo Web" Piko: konfigurasi langkah + penyuntik komponen JS/CSS ringan.

Tur dibuat sendiri (vanilla JS, ~10 KB) tanpa library eksternal. Alasannya: tidak perlu dependency
tambahan, bisa memakai ulang palet/radius/motion Piko, dan harus mengendalikan navigasi halaman
Streamlit (klik menu nav_*) sambil memblokir klik pada UI asli supaya data pengguna aman.
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

import streamlit as st
import streamlit.components.v1 as components

UI_DIR = Path(__file__).resolve().parent
ASSETS_DIR = UI_DIR.parent / "assets"

# Pose Piko untuk pemandu (versi kecil agar payload ringan)
GUIDE_POSES = {
    "waiting": "piko_waiting.png",
    "steady": "piko_steady.png",
    "thinking": "piko_thinking.png",
    "cheering": "piko_cheering.png",
    "celebrate": "piko_celebrate.png",
    "focused": "piko_focused.png",
    "sporty": "piko_sporty.png",
}

# Urutan langkah: dari fitur paling dasar (kenal Piko) sampai fitur lanjutan (riwayat).
STEPS: List[Dict[str, Any]] = [
    {
        "page": "dashboard",
        "target": ".sidebar-brand-card",
        "title": "Kenalan dengan Piko",
        "text": "Ini rumah Piko. Di sini kamu melihat kondisi Piko dan skor check-in minggu ini.",
        "action": "Perhatikan kartu ini. Isinya ikut berubah setiap kamu check-in.",
        "pose": "steady",
        "placement": "right",
        "skipOnMobile": True,
    },
    {
        "page": "dashboard",
        "target": ".piko-tour-hero",
        "title": "Kondisi Piko hari ini",
        "text": "Wajah dan baterai Piko mengikuti energimu. Makin baik kebiasaanmu, makin cerah Piko.",
        "action": "Lihat lingkaran baterai di sisi kanan kartu.",
        "pose": "steady",
    },
    {
        "page": "dashboard",
        "target": ".st-key-hero_cta_checkin",
        "title": "Check-in cepat",
        "text": "Tombol ungu ini jalan pintas untuk mencatat harimu. Cukup kurang dari 30 detik.",
        "action": "Klik tombol Check-in Hari Ini di sini setiap hari. Pada demo ini tombolnya tidak ditekan.",
        "pose": "cheering",
        "placement": "bottom",
    },
    {
        "page": "dashboard",
        "target": ".piko-tour-today",
        "title": "Progres hari ini",
        "text": "Gelas air dan bar tidur memperlihatkan seberapa dekat kamu ke target. Bintang kuning muncul saat target tercapai.",
        "action": "Perhatikan gelas yang terisi ungu dan sisa gelas yang masih kosong.",
        "pose": "sporty",
    },
    {
        "page": "dashboard",
        "target": ".piko-tour-streak",
        "title": "Konsistensi mingguan",
        "text": "Lingkaran bercentang berarti hari itu sudah kamu isi. Bolong satu atau dua hari tidak apa-apa.",
        "action": "Hitung lingkaran bercentang pada 7 hari terakhir.",
        "pose": "celebrate",
    },
    {
        "page": "dashboard",
        "target": ".piko-tour-mission",
        "title": "Misi Piko",
        "text": "Piko memilih satu kebiasaan paling berpengaruh untuk kamu perbaiki minggu ini.",
        "action": "Klik Lihat detail misi di bawah kartu ini untuk membaca target lengkapnya.",
        "pose": "cheering",
    },
    {
        "page": "dashboard",
        "target": ".st-key-nav_checkin",
        "title": "Menu navigasi",
        "text": "Pindah antar halaman lewat menu di sisi kiri. Ada 4 halaman: Dashboard, Check-in, Insight, dan Riwayat.",
        "action": "Klik Quick Check-in di sini. Tekan Lanjut dan tur akan membukanya untukmu.",
        "pose": "steady",
        "placement": "right",
        "skipOnMobile": True,
    },
    {
        "page": "checkin",
        "target": ".st-key-ci_sleep_group",
        "title": "Catat tidur",
        "text": "Geser slider jam tidur. Bar di bawahnya langsung menunjukkan seberapa dekat ke target 7 jam.",
        "action": "Geser slider ini. Di mode demo, perubahan tidak disimpan.",
        "pose": "focused",
    },
    {
        "page": "checkin",
        "target": ".st-key-ci_water_group",
        "title": "Catat air minum",
        "text": "Setiap gelas yang kamu tambah akan terisi dari bawah. Sisa gelas yang perlu diminum ikut dihitung.",
        "action": "Geser slider jumlah gelas untuk mencatat air. Di mode demo, tidak disimpan.",
        "pose": "sporty",
    },
    {
        "page": "checkin",
        "target": ".st-key-ci_activity_group",
        "title": "Olahraga dan kafein",
        "text": "Pilih Ya atau Tidak untuk olahraga, lalu waktu terakhir kamu minum kopi atau teh.",
        "action": "Klik pilihan Ya atau Tidak di sini. Di mode demo, tidak disimpan.",
        "pose": "sporty",
    },
    {
        "page": "checkin",
        "target": ".st-key-ci_mood_group",
        "title": "Energi dan fokus",
        "text": "Nilai energi dan fokusmu dari 1 sampai 5. Ini kunci untuk menemukan pola kebiasaanmu.",
        "action": "Geser kedua slider ini sesuai perasaanmu hari ini.",
        "pose": "thinking",
    },
    {
        "page": "checkin",
        "target": ".piko-tour-preview",
        "title": "Reaksi Piko langsung",
        "text": "Sebelum menyimpan, kamu sudah bisa melihat Piko bereaksi terhadap pilihanmu.",
        "action": "Ubah slider di sebelah kiri dan lihat ekspresi Piko berubah.",
        "pose": "cheering",
    },
    {
        "page": "checkin",
        "target": ".st-key-submit_checkin_btn",
        "title": "Simpan check-in",
        "text": "Jika tanggal sudah terisi, tombol ini memperbarui catatan lama sehingga tidak ada data ganda.",
        "action": "Klik Simpan Check-in untuk menyimpan. Di demo ini tombol tidak ditekan, jadi datamu aman.",
        "pose": "celebrate",
        "placement": "top",
    },
    {
        "page": "insight",
        "target": ".piko-tour-insight",
        "title": "Pola kebiasaanmu",
        "text": "Piko membandingkan hari dengan kebiasaan baik dan tidak, lalu menyebut yang paling memengaruhi energimu.",
        "action": "Baca ringkasan ini. Klik Lihat penjelasan lengkap untuk detailnya.",
        "pose": "thinking",
    },
    {
        "page": "insight",
        "target": "[data-testid=\"stPlotlyChart\"]",
        "title": "Grafik tren",
        "text": "Garis ungu adalah energi, garis putus-putus adalah fokus. Batang pastel menunjukkan kebiasaan pembanding.",
        "action": "Pilih kebiasaan pembanding dan rentang 7 atau 14 catatan di atas grafik.",
        "pose": "thinking",
        "placement": "top",
    },
    {
        "page": "history",
        "target": ".history-card",
        "title": "Riwayat catatan",
        "text": "Lima catatan terbaru tampil lebih dulu. Sisanya ada di tombol Lihat semua.",
        "action": "Lihat satu kartu catatan. Klik Lihat tabel lengkap untuk semua kolom data.",
        "pose": "steady",
    },
    {
        "page": "history",
        "target": "[class*=\"st-key-edit_\"]",
        "title": "Edit dan hapus",
        "text": "Edit memuat ulang catatan ke form check-in. Hapus selalu meminta konfirmasi dulu.",
        "action": "Klik Edit untuk memperbaiki catatan, atau Hapus untuk membuangnya. Di demo ini tidak ditekan.",
        "pose": "cheering",
        "placement": "left",
    },
]


@lru_cache(maxsize=1)
def _guide_images() -> Dict[str, str]:
    """Pose Piko versi kecil (160 px) sebagai data URI."""
    out: Dict[str, str] = {}
    for key, filename in GUIDE_POSES.items():
        path = ASSETS_DIR / filename
        if not path.is_file():
            continue
        try:
            from PIL import Image

            with Image.open(path) as im:
                im = im.convert("RGBA")
                im.thumbnail((160, 160))
                buf = io.BytesIO()
                im.save(buf, format="PNG", optimize=True)
                data = buf.getvalue()
        except Exception:
            data = path.read_bytes()
        out[key] = "data:image/png;base64," + base64.b64encode(data).decode("ascii")
    return out


@lru_cache(maxsize=1)
def _tour_script() -> str:
    js = (UI_DIR / "tour.js").read_text(encoding="utf-8")
    css = (UI_DIR / "tour.css").read_text(encoding="utf-8")
    payload = {"steps": STEPS, "images": _guide_images(), "css": css}
    version = hashlib.sha1((js + json.dumps(payload, sort_keys=True)).encode("utf-8")).hexdigest()[:12]
    payload["version"] = version
    config = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    return js.replace("__PIKO_CONFIG__", config)


def render_tour() -> None:
    """Menyuntikkan komponen tur (modal sapaan, tombol Demo Web, spotlight) ke halaman utama.

    Iframe komponen (same-origin) hanya bertugas memasang <script> ke dokumen induk, sehingga tur
    berjalan di halaman utama dan tetap hidup saat Streamlit melakukan rerun.
    """
    code = json.dumps(_tour_script()).replace("</", "<\\/")
    loader = (
        "<script>(function(){"
        "try{var p=window.parent,d=p.document;"
        "var old=d.getElementById('piko-tour-script');if(old){old.remove();}"
        "var s=d.createElement('script');s.id='piko-tour-script';"
        f"s.textContent={code};"
        "d.head.appendChild(s);"
        "}catch(e){console.error('Piko tour gagal dimuat',e);}"
        "})();</script>"
    )
    components.html(loader, height=0)
