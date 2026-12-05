"""Komponen visual progres bertema Piko (SVG + CSS murni, tanpa library chart tambahan).

Semua fungsi mengembalikan string HTML untuk dirender via ``st.markdown(..., unsafe_allow_html=True)``.
Setiap visualisasi punya label teks yang terlihat + ``role="img"`` dan ``aria-label`` agar tetap
terbaca tanpa mengandalkan warna. Animasi hanya memakai transform/opacity (lihat CSS ``.pk-*`` di main.py).
"""

from __future__ import annotations

import html
from typing import Any, Dict, List, Optional

from piko_engine import svg_icon

WATER_TARGET = 8
SLEEP_TARGET = 7.0


def _pct(value: float, target: float) -> float:
    if target <= 0:
        return 0.0
    return max(0.0, min(1.0, float(value) / float(target)))


def _fmt_num(value: float) -> str:
    """5.0 -> '5', 7.5 -> '7.5'."""
    return f"{value:g}"


# ----------------------------------------------------------------------------- Gelas air
def _glass_svg(filled: bool, index: int, animate: bool) -> str:
    liquid = ""
    if filled:
        anim_cls = " is-new" if animate else ""
        liquid = (
            f'<path class="pk-glass-liquid{anim_cls}" style="--i:{index};" '
            'd="M5.6 10 H18.4 L16.9 26.4 Q16.8 27.1 16.1 27.1 H7.9 Q7.2 27.1 7.1 26.4 Z"/>'
            '<path class="pk-glass-shine" d="M8 13 L8.6 23" />'
        )
    return (
        '<svg class="pk-glass" viewBox="0 0 24 30" width="26" height="32" aria-hidden="true" focusable="false">'
        f"{liquid}"
        '<path class="pk-glass-outline" '
        'd="M3.8 3.2 H20.2 L18.3 26.9 Q18.1 28.6 16.4 28.6 H7.6 Q5.9 28.6 5.7 26.9 Z"/>'
        "</svg>"
    )


def water_glasses_html(
    current: int,
    target: int = WATER_TARGET,
    animate_from: Optional[int] = 0,
    compact: bool = False,
) -> str:
    """Deretan ikon gelas: terisi = sudah diminum, outline = belum.

    ``animate_from``: gelas dengan indeks >= nilai ini diberi animasi isi (fill naik dari bawah).
    Gunakan ``None`` untuk mematikan animasi.
    """
    current = max(0, int(current))
    target = max(1, int(target))
    shown = min(current, target)
    remaining = max(0, target - current)
    extra = max(0, current - target)
    complete = current >= target

    glasses = "".join(
        _glass_svg(
            filled=i < shown,
            index=max(0, i - (animate_from or 0)),
            animate=animate_from is not None and i >= (animate_from or 0),
        )
        for i in range(target)
    )

    if complete:
        status = "Target air tercapai!" if extra == 0 else f"Target tercapai, +{extra} gelas ekstra"
        aria = f"Air minum {current} dari {target} gelas. Target tercapai."
        badge = f'<span class="pk-complete-badge">{svg_icon("sparkle_fill", size=14, extra_class="piko-star-twinkle")}<span>{status}</span></span>'
    else:
        status = f"Sisa {remaining} gelas lagi"
        aria = f"Air minum {current} dari {target} gelas. Sisa {remaining} gelas."
        badge = f'<span class="pk-viz-sub">{status}</span>'

    cls = "pk-water" + (" is-complete" if complete else "") + (" is-compact" if compact else "")
    return (
        f'<div class="{cls}" role="img" aria-label="{html.escape(aria)}">'
        f'<div class="pk-glass-row">{glasses}</div>'
        f'<div class="pk-viz-caption">'
        f'<span class="pk-viz-value">{current} <small>/ {target} gelas</small></span>'
        f"{badge}"
        f"</div>"
        f"</div>"
    )


# ----------------------------------------------------------------------------- Progress bar
def progress_bar_html(
    value: float,
    target: float,
    label: str,
    unit: str = "",
    value_text: Optional[str] = None,
    sub_text: Optional[str] = None,
    pct_override: Optional[float] = None,
) -> str:
    """Progress bar berujung bulat. Fill dianimasikan dengan translateX (transform)."""
    pct = _pct(value, target) if pct_override is None else max(0.0, min(1.0, pct_override))
    complete = pct >= 1.0
    shown_value = value_text or f"{_fmt_num(value)} / {_fmt_num(target)} {unit}".strip()
    if sub_text is None:
        sub_text = "Target tercapai!" if complete else f"{round(pct * 100)}% dari target"
    aria = f"{label}: {shown_value}. {sub_text}"
    star = (
        f'<span class="pk-bar-star">{svg_icon("sparkle_fill", size=16, extra_class="piko-star-twinkle")}</span>'
        if complete
        else ""
    )
    return (
        f'<div class="pk-bar{" is-complete" if complete else ""}" role="img" aria-label="{html.escape(aria)}">'
        f'<div class="pk-bar-head">'
        f'<span class="pk-bar-label">{html.escape(label)}</span>'
        f'<span class="pk-bar-value">{html.escape(shown_value)}</span>'
        f"</div>"
        f'<div class="pk-bar-track"><div class="pk-bar-fill" style="width:{max(pct * 100, 4):.1f}%;"></div>{star}</div>'
        f'<div class="pk-viz-sub">{html.escape(sub_text)}</div>'
        f"</div>"
    )


# ----------------------------------------------------------------------------- Ring / donut
def ring_html(
    value: float,
    maximum: float,
    center_text: str,
    label: str,
    size: int = 96,
    stroke: int = 10,
    aria_extra: str = "",
) -> str:
    """Ring progress (donut) SVG. Muncul dengan animasi pop (scale + opacity)."""
    pct = _pct(value, maximum)
    complete = pct >= 1.0
    radius = (size - stroke) / 2
    circ = 2 * 3.14159265 * radius
    offset = circ * (1 - pct)
    aria = f"{label}: {center_text}. {aria_extra}".strip()
    return (
        f'<div class="pk-ring{" is-complete" if complete else ""}" role="img" aria-label="{html.escape(aria)}" '
        f'style="--pk-ring-size:{size}px;">'
        f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" aria-hidden="true" focusable="false">'
        f'<circle class="pk-ring-track" cx="{size / 2}" cy="{size / 2}" r="{radius}" stroke-width="{stroke}" fill="none"/>'
        f'<circle class="pk-ring-fill" cx="{size / 2}" cy="{size / 2}" r="{radius}" stroke-width="{stroke}" fill="none" '
        f'stroke-dasharray="{circ:.2f}" stroke-dashoffset="{offset:.2f}" '
        f'transform="rotate(-90 {size / 2} {size / 2})"/>'
        f"</svg>"
        f'<div class="pk-ring-center"><span class="pk-ring-value">{html.escape(center_text)}</span></div>'
        f'<div class="pk-ring-label">{html.escape(label)}</div>'
        f"</div>"
    )


# ----------------------------------------------------------------------------- Checklist 7 hari
def week_checklist_html(days_status: List[Dict[str, Any]]) -> str:
    """Deretan 7 lingkaran: tercentang = sudah check-in pada hari itu."""
    filled = sum(1 for d in days_status if d.get("filled"))
    items = []
    for d in days_status:
        is_today = d.get("is_today")
        name = "Hari ini" if is_today else d.get("day_short", "")
        if d.get("filled"):
            cls = "pk-day is-done"
            inner = svg_icon("check", size=16, color="#FFFDFB")
            state = "sudah check-in"
        elif is_today:
            cls = "pk-day is-today"
            inner = '<span class="pk-day-dot"></span>'
            state = "belum check-in"
        else:
            cls = "pk-day"
            inner = ""
            state = "kosong"
        items.append(
            f'<li class="{cls}" title="{html.escape(d.get("date", ""))}">'
            f'<span class="pk-day-circle">{inner}</span>'
            f'<span class="pk-day-name">{html.escape(name)}</span>'
            f'<span class="pk-sr">{html.escape(name)}: {state}</span>'
            f"</li>"
        )
    return (
        f'<ul class="pk-week" role="img" aria-label="Check-in {filled} dari 7 hari terakhir">'
        f'{"".join(items)}</ul>'
    )


# ----------------------------------------------------------------------------- Perbandingan 2 kelompok
def compare_bars_html(label_a: str, avg_a: float, label_b: str, avg_b: float, maximum: float = 5.0) -> str:
    """Dua bar pendek untuk membandingkan rata-rata energi dua kelompok hari."""
    rows = []
    for lbl, val, cls in ((label_a, avg_a, "is-a"), (label_b, avg_b, "is-b")):
        pct = _pct(val, maximum)
        rows.append(
            f'<div class="pk-cmp-row {cls}">'
            f'<span class="pk-cmp-label">{html.escape(lbl)}</span>'
            f'<span class="pk-cmp-track"><span class="pk-cmp-fill" style="width:{max(pct * 100, 4):.1f}%;"></span></span>'
            f'<span class="pk-cmp-val">{val:.1f}</span>'
            f"</div>"
        )
    aria = f"Rata-rata energi: {label_a} {avg_a:.1f} dari 5, {label_b} {avg_b:.1f} dari 5"
    return f'<div class="pk-cmp" role="img" aria-label="{html.escape(aria)}">{"".join(rows)}</div>'


# ----------------------------------------------------------------------------- Statistik sederhana
def stat_html(value: str, label: str, icon: str = "") -> str:
    """Angka utama besar & tebal, label kecil redup di bawahnya."""
    icon_html = f'<span class="pk-stat-icon">{svg_icon(icon, size=18, color="#7B4AA5")}</span>' if icon else ""
    return (
        f'<div class="pk-stat">{icon_html}'
        f'<div class="pk-stat-value">{html.escape(value)}</div>'
        f'<div class="pk-stat-label">{html.escape(label)}</div>'
        f"</div>"
    )


def first_sentence(text: str) -> str:
    """Ambil kalimat pertama agar copy di kartu tetap ringkas."""
    text = (text or "").strip()
    for sep in (". ", "! ", "? "):
        idx = text.find(sep)
        if 0 < idx < 160:
            return text[: idx + 1]
    return text
