"""Mesin penentu ekspresi maskot Piko, persentase baterai, palet tema, ikon SVG, dan aset gambar."""

from __future__ import annotations

import base64
from collections import deque
import io
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

# Cache gambar base64 agar deteksi background & encoding berjalan instan di setiap rerun
_IMAGE_B64_CACHE: Dict[Tuple[str, float], str] = {}

# Metadata deskripsi alt-text & fallback SVG bertema Piko (rubah/kucing ungu pastel 3D clay)
PIKO_PLACEHOLDER_META: Dict[str, Dict[str, str]] = {
    "piko_logo.png": {
        "variant": "steady",
        "alt": "Maskot Piko — Logo Pendamping Kebiasaan",
    },
    "piko_waiting.png": {
        "variant": "waiting",
        "alt": "Maskot Piko melambai menyapa menunggu check-in hari ini",
    },
    "piko_charged.png": {
        "variant": "charged",
        "alt": "Maskot Piko berenergi penuh dengan kilau bintang kuning",
    },
    "piko_steady.png": {
        "variant": "steady",
        "alt": "Maskot Piko tersenyum tenang dengan kondisi energi stabil",
    },
    "piko_sleepy.png": {
        "variant": "sleepy",
        "alt": "Maskot Piko mengantuk beristirahat saat baterai rendah",
    },
    "piko_thirsty.png": {
        "variant": "thirsty",
        "alt": "Maskot Piko mengingatkan untuk minum air putih",
    },
    "piko_caffeinated.png": {
        "variant": "caffeinated",
        "alt": "Maskot Piko bermata lebar karena efek kafein sore-malam",
    },
    "piko_sporty.png": {
        "variant": "sporty",
        "alt": "Maskot Piko bersemangat mengangkat tangan setelah olahraga",
    },
    "piko_focused.png": {
        "variant": "focused",
        "alt": "Maskot Piko memegang papan daftar dengan ekspresi fokus",
    },
    "piko_celebrate.png": {
        "variant": "celebrate",
        "alt": "Maskot Piko melompat gembira merayakan pencapaian konsistensi",
    },
    "piko_thinking.png": {
        "variant": "thinking",
        "alt": "Maskot Piko berpikir membaca pola kebiasaan dan energi",
    },
    "piko_cheering.png": {
        "variant": "cheering",
        "alt": "Maskot Piko memberi semangat hangat untuk misi minggu ini",
    },
}

# Ikon SVG bergaya Lucide dengan sudut bulat (stroke-linecap/join round) pengganti emoji
LUCIDE_ICONS: Dict[str, str] = {
    "moon": (
        '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>'
    ),
    "droplet": (
        '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"/>'
    ),
    "activity": (
        '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>'
    ),
    "coffee": (
        '<path d="M10 2v2"/><path d="M14 2v2"/>'
        '<path d="M16 8a1 1 0 0 1 1 1v8a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V9a1 1 0 0 1 1-1h14a4 4 0 1 1 0 8h-1"/>'
    ),
    "zap": (
        '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>'
    ),
    "target": (
        '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>'
    ),
    "calendar": (
        '<path d="M8 2v4"/><path d="M16 2v4"/>'
        '<rect width="18" height="18" x="3" y="4" rx="3"/>'
        '<path d="M3 10h18"/>'
    ),
    "sparkles": (
        '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>'
    ),
    "check": (
        '<path d="M20 6 9 17l-5-5"/>'
    ),
    "chart": (
        '<path d="M3 3v16a2 2 0 0 0 2 2h16"/>'
        '<path d="m19 9-5 5-4-4-3 3"/>'
    ),
    "history": (
        '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>'
        '<path d="M3 3v5h5"/><path d="M12 7v5l4 2"/>'
    ),
    "message": (
        '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>'
    ),
}


def svg_icon(name: str, size: int = 18, color: str = "currentColor", extra_class: str = "") -> str:
    """Merender ikon garis SVG bulat (Lucide-style) atau bintang dekoratif Piko."""
    cls_attr = f' class="piko-svg-icon {extra_class}"' if extra_class else ' class="piko-svg-icon"'
    if name == "star_fill":
        return (
            f'<svg{cls_attr} width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="#FFD23F" stroke="#7B4AA5" stroke-width="1.6" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">'
            f'<path d="M12 2.4l2.75 5.85 6.45.85-4.7 4.48 1.18 6.42L12 16.9l-5.68 3.1 1.18-6.42-4.7-4.48 6.45-.85L12 2.4z"/>'
            f"</svg>"
        )
    if name == "sparkle_fill":
        return (
            f'<svg{cls_attr} width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="#FFD23F" stroke="none" aria-hidden="true">'
            f'<path d="M12 2L14.4 9.6L22 12L14.4 14.4L12 22L9.6 14.4L2 12L9.6 9.6L12 2Z"/>'
            f"</svg>"
        )

    inner = LUCIDE_ICONS.get(name, LUCIDE_ICONS["sparkles"])
    return (
        f'<svg{cls_attr} width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{inner}</svg>'
    )


# Bank pesan dialog kontekstual berbahasa Indonesia yang santai & suportif (tanpa emoji berlebih)
DIALOGUE_BANK: Dict[str, str] = {
    "waiting": (
        "Halo! Piko belum tahu kabar energimu hari ini nih. "
        "Yuk luangkan 20 detik buat check-in santai—apapun kondisimu hari ini tetap valid kok!"
    ),
    "thirsty_low": (
        "Tenggorokan Piko ikut terasa kering nih! Hari ini energimu lagi turun dan minum airmu masih "
        "di bawah 4 gelas. Yuk ambil segelas air putih dulu sambil istirahat sebentar."
    ),
    "thirsty_ok": (
        "Energi hari ini lumayan oke, tapi Piko lihat kamu baru minum sedikit air (< 4 gelas). "
        "Jangan lupa isi ulang botol minummu ya biar gak gampang pusing!"
    ),
    "caffeinated_low": (
        "Ngopi sore atau malam memang menggoda pas lagi sibuk, tapi hati-hati bikin jam tidurmu mundur ya. "
        "Malam ini coba rileks lebih awal supaya besok bateraimu penuh lagi!"
    ),
    "caffeinated_ok": (
        "Wah, ada asupan kafein sore-malam hari ini! Nikmati sisa aktivitasmu, tapi jangan lupa "
        "imbangi dengan air putih dan matikan layar lebih cepat sebelum tidur nanti ya."
    ),
    "sporty": (
        "Keren banget sudah sempetin gerak badan hari ini! Kelihatan jelas energimu jadi lebih hidup. "
        "Pertahankan ritme asyik ini tanpa perlu memaksakan diri ya!"
    ),
    "focused": (
        "Mode fokusmu lagi tajam banget hari ini! Manfaatkan momen produktif ini buat cicil hal penting, "
        "dan tetap selingi peregangan tipis tiap sejam ya."
    ),
    "charged": (
        "Wih, baterai Piko ikut penuh! Kombinasi istirahat dan kebiasaanmu bikin energi hari ini "
        "super prima. Selamat menjalani hari dengan perasaan ringan!"
    ),
    "steady": (
        "Ritme hari ini terasa hangat dan stabil! Gak harus selalu meledak-ledak kok—energi yang "
        "konsisten kayak gini justru enak banget buat nyicil aktivitas harianmu."
    ),
    "sleepy_short_sleep": (
        "Baterai hari ini lagi agak redup habis tidur kurang dari 6 jam, dan itu manusiawi banget. "
        "Hari ini ambil langkah pelan aja ya, utamakan tugas terpenting lalu istirahat lebih cepat malam nanti."
    ),
    "sleepy": (
        "Kelihatannya tubuhmu lagi butuh jeda ekstra hari ini. Gak apa-apa banget kalau belum bisa 100%—"
        "pelan-pelan aja, tarik napas, dan beri ruang buat dirimu pulih malam ini ya."
    ),
}


def _color_distance(c1: Tuple[int, int, int], c2: Tuple[int, int, int]) -> float:
    return ((c1[0] - c2[0]) ** 2 + (c1[1] - c2[1]) ** 2 + (c1[2] - c2[2]) ** 2) ** 0.5


def _load_and_prepare_png_b64(asset_path: Path) -> str:
    """
    Membaca file PNG maskot Piko. Jika background gambar terdeteksi tidak transparan
    (mis. putih/krem solid di keempat sudut), otomatis menghapus latar tepi dengan flood-fill
    halus agar menyatu sempurna dengan permukaan web Piko.
    """
    mtime = asset_path.stat().st_mtime
    cache_key = (str(asset_path), mtime)
    if cache_key in _IMAGE_B64_CACHE:
        return _IMAGE_B64_CACHE[cache_key]

    raw_bytes = asset_path.read_bytes()
    try:
        from PIL import Image

        with Image.open(io.BytesIO(raw_bytes)) as img:
            rgba = img.convert("RGBA")
            w, h = rgba.size
            corners = [
                rgba.getpixel((0, 0)),
                rgba.getpixel((w - 1, 0)),
                rgba.getpixel((0, h - 1)),
                rgba.getpixel((w - 1, h - 1)),
            ]

            # Jika keempat sudut memiliki alpha tinggi (tidak transparan) & warna seragam -> hapus latar tepi
            if all(px[3] > 235 for px in corners):
                bg_ref = (corners[0][0], corners[0][1], corners[0][2])
                if all(_color_distance((px[0], px[1], px[2]), bg_ref) <= 32 for px in corners):
                    pixels = rgba.load()
                    visited = bytearray(w * h)
                    queue: deque[Tuple[int, int]] = deque()

                    for x in range(w):
                        queue.append((x, 0))
                        queue.append((x, h - 1))
                    for y in range(h):
                        queue.append((0, y))
                        queue.append((w - 1, y))

                    while queue:
                        cx, cy = queue.popleft()
                        idx = cy * w + cx
                        if visited[idx]:
                            continue
                        visited[idx] = 1

                        r, g, b, a = pixels[cx, cy]
                        dist = _color_distance((r, g, b), bg_ref)
                        if dist <= 34:
                            # Feather lembut di batas tepi karakter
                            new_alpha = 0 if dist <= 20 else int(((dist - 20) / 14.0) * a)
                            pixels[cx, cy] = (r, g, b, new_alpha)
                            if cx > 0:
                                queue.append((cx - 1, cy))
                            if cx + 1 < w:
                                queue.append((cx + 1, cy))
                            if cy > 0:
                                queue.append((cx, cy - 1))
                            if cy + 1 < h:
                                queue.append((cx, cy + 1))

                    buf = io.BytesIO()
                    rgba.save(buf, format="PNG", optimize=True)
                    raw_bytes = buf.getvalue()
    except Exception:
        # Jika PIL tidak tersedia, gunakan byte PNG apa adanya tanpa gagal
        pass

    encoded = base64.b64encode(raw_bytes).decode("ascii")
    _IMAGE_B64_CACHE[cache_key] = encoded
    return encoded


def _build_placeholder_svg(basename: str, size: int = 160, alt_text: str = "Maskot Piko") -> str:
    """Fallback SVG bertema rubah/kucing ungu pastel Piko dengan syal bintang kuning jika PNG belum ada."""
    meta = PIKO_PLACEHOLDER_META.get(basename, {"variant": "steady", "alt": alt_text})
    variant = meta["variant"]
    label_alt = alt_text or meta["alt"]

    eyes_svg = (
        '<ellipse cx="78" cy="98" rx="6.5" ry="8" fill="#3F1D58"/>'
        '<ellipse cx="122" cy="98" rx="6.5" ry="8" fill="#3F1D58"/>'
        '<circle cx="80" cy="95" r="2.3" fill="#FFFFFF"/>'
        '<circle cx="124" cy="95" r="2.3" fill="#FFFFFF"/>'
    )
    mouth_svg = (
        '<path d="M91 109 Q95.5 114 100 109 Q104.5 114 109 109" '
        'stroke="#3F1D58" stroke-width="3.6" stroke-linecap="round" fill="none"/>'
    )

    if variant in ("charged", "celebrate", "cheering"):
        eyes_svg = (
            '<path d="M70 99 Q78 89 86 99" stroke="#3F1D58" stroke-width="4.2" stroke-linecap="round" fill="none"/>'
            '<path d="M114 99 Q122 89 130 99" stroke="#3F1D58" stroke-width="4.2" stroke-linecap="round" fill="none"/>'
        )
        mouth_svg = '<path d="M89 107 Q100 121 111 107 Z" fill="#F9B8C2" stroke="#3F1D58" stroke-width="3"/>'
    elif variant == "sleepy":
        eyes_svg = (
            '<path d="M70 99 Q78 105 86 99" stroke="#3F1D58" stroke-width="4" stroke-linecap="round" fill="none"/>'
            '<path d="M114 99 Q122 105 130 99" stroke="#3F1D58" stroke-width="4" stroke-linecap="round" fill="none"/>'
        )
        mouth_svg = '<circle cx="100" cy="111" r="4" fill="#3F1D58"/>'

    display_path = f"assets/{basename}"
    return (
        f'<div class="piko-illustration-box piko-mascot-float" style="max-width:{size + 20}px;">'
        f'<svg viewBox="0 0 200 190" width="{size}" height="{int(size * 0.95)}" '
        f'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label_alt}">'
        f'<circle cx="100" cy="98" r="76" fill="#E6C6F7" opacity="0.55"/>'
        f'<path d="M52 74 Q45 34 78 52 Z" fill="#7B4AA5"/>'
        f'<path d="M148 74 Q155 34 122 52 Z" fill="#7B4AA5"/>'
        f'<ellipse cx="100" cy="100" rx="54" ry="47" fill="#CDA8E6"/>'
        f'<ellipse cx="100" cy="105" rx="43" ry="34" fill="#FBEBE0"/>'
        f'<ellipse cx="66" cy="108" rx="8.5" ry="5" fill="#F9B8C2"/>'
        f'<ellipse cx="134" cy="108" rx="8.5" ry="5" fill="#F9B8C2"/>'
        f"{eyes_svg}"
        f"{mouth_svg}"
        f'<rect x="64" y="136" width="72" height="16" rx="8" fill="#7B4AA5"/>'
        f'<path d="M100 132l3.8 7.8 8.6 1.2-6.2 6 1.5 8.5L100 151l-7.7 4.5 1.5-8.5-6.2-6 8.6-1.2z" fill="#FFD23F"/>'
        f"</svg>"
        f'<div class="piko-asset-caption"><code>{display_path}</code></div>'
        f"</div>"
    )


def get_piko_image_html(
    filename: str,
    size: int = 160,
    alt_text: Optional[str] = None,
    floating: bool = True,
) -> str:
    """Mengembalikan HTML gambar PNG Piko dari assets/ (dengan animasi idle halus) atau fallback SVG."""
    basename = Path(filename).name
    asset_path = ASSETS_DIR / basename
    meta = PIKO_PLACEHOLDER_META.get(basename, {"variant": "steady", "alt": f"Maskot Piko ({basename})"})
    resolved_alt = alt_text or meta["alt"]
    motion_cls = "piko-mascot-float" if floating else "piko-mascot-static"

    if asset_path.is_file():
        try:
            encoded = _load_and_prepare_png_b64(asset_path)
            return (
                f'<div class="piko-illustration-box {motion_cls}" style="max-width:{size + 14}px;">'
                f'<img src="data:image/png;base64,{encoded}" alt="{resolved_alt}" '
                f'class="piko-mascot-img" '
                f'style="width:{size}px; max-width:100%; height:auto; object-fit:contain;" />'
                f"</div>"
            )
        except OSError:
            return _build_placeholder_svg(basename, size=size, alt_text=resolved_alt)

    return _build_placeholder_svg(basename, size=size, alt_text=resolved_alt)


def get_piko_image(filename: str, width: int = 160, as_html: bool = False) -> Optional[str]:
    """
    Helper utama penampil maskot Piko:
    - Jika file PNG ada di assets/: tampilkan PNG secara proporsional.
    - Jika file belum ada: tampilkan placeholder SVG rapi bertuliskan nama file yang dibutuhkan.
    """
    html_block = get_piko_image_html(filename=filename, size=width)
    if as_html:
        return html_block

    import streamlit as st

    st.markdown(html_block, unsafe_allow_html=True)
    return None


def _compute_battery_percent(today_log: Dict[str, Any]) -> int:
    """Menghitung persentase baterai Piko (15%–100%) berdasarkan energi dan kebiasaan hari ini."""
    energy = int(today_log.get("energy", 3))
    focus = int(today_log.get("focus", 3))
    sleep_hours = float(today_log.get("sleep_hours", 7.0))
    water_glasses = int(today_log.get("water_glasses", 6))

    base_map = {1: 20, 2: 40, 3: 64, 4: 84, 5: 96}
    score = base_map.get(energy, 64)
    score += (focus - 3) * 2
    if sleep_hours >= 7.0:
        score += 2
    elif sleep_hours < 5.5:
        score -= 3

    if water_glasses >= 6:
        score += 2
    elif water_glasses < 4:
        score -= 3

    return max(15, min(100, score))


def get_piko_state(today_log: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Menentukan state harian Piko berdasarkan log hari ini.
    Mengembalikan: image_path, status_label, battery_percent, theme_color, message,
    serta properti palet dunia Piko (lavender, purple, cream, blush, star).
    """
    if not today_log:
        return {
            "image_path": "assets/piko_waiting.png",
            "status_label": "Menunggu Check-in",
            "battery_percent": 0,
            "theme_color": "#7B4AA5",
            "message": DIALOGUE_BANK["waiting"],
            "bg_gradient": "linear-gradient(135deg, #FFF7F0 0%, #F0D9FA 100%)",
            "border_color": "#CDA8E6",
            "badge_bg": "#E6C6F7",
            "badge_text": "#3F1D58",
            "context_note": "Belum ada catatan hari ini",
            "mood_key": "waiting",
        }

    energy = int(today_log.get("energy", 3))
    focus = int(today_log.get("focus", 3))
    sleep_hours = float(today_log.get("sleep_hours", 7.0))
    water_glasses = int(today_log.get("water_glasses", 6))
    exercise = bool(today_log.get("exercise", False))
    caffeine = str(today_log.get("caffeine", "Tidak"))

    battery_percent = _compute_battery_percent(today_log)

    # 1. Kondisi dasar & palet selaras design tokens Piko
    if energy >= 4:
        status_label = "Super Charged"
        base_image = "assets/piko_charged.png"
        theme_color = "#A062C8"
        bg_gradient = "linear-gradient(135deg, #FFF7E2 0%, #E6C6F7 58%, #FBEBE0 100%)"
        border_color = "#A062C8"
        badge_bg = "#FFD23F"
        badge_text = "#3F1D58"
        mood_key = "charged"
        base_msg = DIALOGUE_BANK["charged"]
    elif energy == 3:
        status_label = "Steady"
        base_image = "assets/piko_steady.png"
        theme_color = "#A062C8"
        bg_gradient = "linear-gradient(135deg, #FBEBE0 0%, #FADBE2 52%, #EED4FA 100%)"
        border_color = "#CDA8E6"
        badge_bg = "#F9B8C2"
        badge_text = "#3F1D58"
        mood_key = "steady"
        base_msg = DIALOGUE_BANK["steady"]
    else:
        status_label = "Low Battery"
        base_image = "assets/piko_sleepy.png"
        theme_color = "#7B4AA5"
        bg_gradient = "linear-gradient(135deg, #E6C6F7 0%, #EFE0FA 58%, #F7E8DF 100%)"
        border_color = "#B78ED6"
        badge_bg = "#DBC0F2"
        badge_text = "#3F1D58"
        mood_key = "sleepy"
        base_msg = (
            DIALOGUE_BANK["sleepy_short_sleep"]
            if sleep_hours < 6.0
            else DIALOGUE_BANK["sleepy"]
        )

    # 2. Override ekspresi kontekstual jika ada kebiasaan yang menonjol
    image_path = base_image
    message = base_msg
    context_note = "Kondisi Harian"

    if water_glasses < 4:
        image_path = "assets/piko_thirsty.png"
        context_note = f"Perlu Air Putih ({water_glasses} gelas)"
        message = DIALOGUE_BANK["thirsty_low"] if energy <= 2 else DIALOGUE_BANK["thirsty_ok"]
    elif caffeine == "Sore-Malam":
        image_path = "assets/piko_caffeinated.png"
        context_note = "Kafein Sore-Malam"
        message = (
            DIALOGUE_BANK["caffeinated_low"]
            if energy <= 2
            else DIALOGUE_BANK["caffeinated_ok"]
        )
    elif exercise and energy >= 3:
        image_path = "assets/piko_sporty.png"
        context_note = f"Aktif Olahraga ({today_log.get('exercise_minutes', 0)} mnt)"
        message = DIALOGUE_BANK["sporty"]
    elif focus >= 4 and energy >= 3:
        image_path = "assets/piko_focused.png"
        context_note = f"Fokus Tinggi ({focus}/5)"
        message = DIALOGUE_BANK["focused"]

    return {
        "image_path": image_path,
        "status_label": status_label,
        "battery_percent": battery_percent,
        "theme_color": theme_color,
        "message": message,
        "bg_gradient": bg_gradient,
        "border_color": border_color,
        "badge_bg": badge_bg,
        "badge_text": badge_text,
        "context_note": context_note,
        "mood_key": mood_key,
    }
