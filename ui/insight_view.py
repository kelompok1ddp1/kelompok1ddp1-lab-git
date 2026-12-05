"""Halaman Insight & Grafik: Korelasi Kebiasaan vs Energi, Misi Piko Minggu Ini, dan Grafik Plotly."""

from __future__ import annotations

import html
import re
from typing import Any, Dict, List

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from analytics import calculate_correlations, get_weekly_mission
from piko_engine import get_piko_image_html, svg_icon
from ui.components import compare_bars_html, first_sentence, progress_bar_html


def _md_bold_to_html(text: str) -> str:
    """Mengubah tanda **bold** sederhana menjadi tag <strong> setelah di-escape."""
    escaped = html.escape(text)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)


def _build_trend_chart(df_window: pd.DataFrame, habit_option: str) -> go.Figure:
    """Membangun grafik interaktif Plotly bernuansa dunia Piko."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Seri pembanding kebiasaan pada sumbu Y sekunder (bar lembut pastel Piko)
    if habit_option == "Jam Tidur":
        habit_y = df_window["sleep_hours"]
        habit_name = "Jam Tidur (jam)"
        bar_color = "rgba(205, 168, 230, 0.45)"
        bar_line = "rgba(123, 74, 165, 0.55)"
        y2_title = "Jam Tidur (jam)"
        y2_range = [0, 12]
        hover_suffix = " jam"
    elif habit_option == "Gelas Air":
        habit_y = df_window["water_glasses"]
        habit_name = "Gelas Air (gelas)"
        bar_color = "rgba(230, 198, 247, 0.55)"
        bar_line = "rgba(160, 98, 200, 0.60)"
        y2_title = "Gelas Air"
        y2_range = [0, 15]
        hover_suffix = " gelas"
    else:
        habit_y = df_window["exercise_minutes"]
        habit_name = "Olahraga (menit)"
        bar_color = "rgba(249, 184, 194, 0.48)"
        bar_line = "rgba(160, 98, 200, 0.55)"
        max_ex = max(45, int(df_window["exercise_minutes"].max() or 30) + 10)
        y2_title = "Durasi Olahraga (mnt)"
        y2_range = [0, max_ex]
        hover_suffix = " mnt"

    fig.add_trace(
        go.Bar(
            x=df_window["label_date"],
            y=habit_y,
            name=habit_name,
            marker=dict(color=bar_color, line=dict(color=bar_line, width=1.4), cornerradius=8),
            hovertemplate=f"<b>%{{x}}</b><br>{habit_name}: %{{y}}{hover_suffix}<extra></extra>",
        ),
        secondary_y=True,
    )

    # Garis Energi (1–5) — Deep Purple Piko dengan titik aksen bintang kuning
    fig.add_trace(
        go.Scatter(
            x=df_window["label_date"],
            y=df_window["energy"],
            name="Energi (1–5)",
            mode="lines+markers",
            line=dict(color="#7B4AA5", width=3.8, shape="spline", smoothing=0.6),
            marker=dict(size=10, color="#FFD23F", line=dict(width=2.4, color="#7B4AA5")),
            hovertemplate="<b>%{x}</b><br>Energi: %{y}/5<extra></extra>",
        ),
        secondary_y=False,
    )

    # Garis Fokus (1–5) — Primary Purple Piko dengan aksen blush
    fig.add_trace(
        go.Scatter(
            x=df_window["label_date"],
            y=df_window["focus"],
            name="Fokus (1–5)",
            mode="lines+markers",
            line=dict(color="#A062C8", width=3.0, dash="dot", shape="spline", smoothing=0.6),
            marker=dict(size=9, color="#F9B8C2", symbol="diamond", line=dict(width=2, color="#7B4AA5")),
            hovertemplate="<b>%{x}</b><br>Fokus: %{y}/5<extra></extra>",
        ),
        secondary_y=False,
    )

    fig.update_layout(
        height=395,
        margin=dict(l=18, r=18, t=46, b=22),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255, 252, 249, 0.78)",
        hovermode="x unified",
        font=dict(family="Nunito, -apple-system, BlinkMacSystemFont, sans-serif", color="#3F1D58"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.04,
            xanchor="left",
            x=0,
            bgcolor="rgba(255, 253, 251, 0.85)",
            bordercolor="#CDA8E6",
            borderwidth=1,
        ),
        bargap=0.42,
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="#CDA8E6",
        tickfont=dict(size=12, color="#3F1D58"),
    )
    fig.update_yaxes(
        title_text="Skor Energi & Fokus (1–5)",
        range=[0.5, 5.4],
        dtick=1,
        gridcolor="rgba(205, 168, 230, 0.32)",
        secondary_y=False,
    )
    fig.update_yaxes(
        title_text=y2_title,
        range=y2_range,
        showgrid=False,
        secondary_y=True,
    )
    return fig


def _factor_card_html(idx: int, factor: Dict[str, Any]) -> str:
    """Kartu satu faktor: judul singkat, bar perbandingan, dan selisih persen."""
    if factor["computable"]:
        pct_val = factor["pct_diff"]
        sign = "+" if pct_val > 0 else ""
        is_positive_effect = (pct_val < 0) if factor["is_inverse_habit"] else (pct_val >= 0)
        pill_bg = "#FFD23F" if idx == 0 else ("#E6C6F7" if is_positive_effect else "#F9B8C2")
        badge_txt = f"{sign}{pct_val:.0f}%"
        bars = compare_bars_html(
            factor["group_a_label"], factor["avg_a"], factor["group_b_label"], factor["avg_b"]
        )
        sub = f"{factor['count_a']} hari vs {factor['count_b']} hari"
    else:
        pill_bg = "#F3E4FA"
        badge_txt = "N/A"
        bars = '<div class="corr-sub">Butuh lebih banyak variasi hari.</div>'
        sub = ""
    return (
        f'<div class="corr-mini-card">'
        f'<div class="corr-score-row"><span class="corr-rank">Dampak #{idx + 1}</span>'
        f'<span class="corr-pct-pill" style="background:{pill_bg}; color:#3F1D58;">{badge_txt}</span></div>'
        f'<div class="corr-title">{html.escape(factor["title"])}</div>'
        f"{bars}"
        f'<div class="corr-sub">{html.escape(sub)}</div>'
        f"</div>"
    )


def render_insight(logs: List[Dict[str, Any]]) -> None:
    """Merender halaman Insight & Grafik dengan progressive disclosure."""
    corr = calculate_correlations(logs)
    mission = get_weekly_mission(logs)

    spark_icon = svg_icon("sparkles", size=14, color="#7B4AA5")
    st.markdown(
        f'<div class="page-header">'
        f'<div class="page-eyebrow">{spark_icon}<span>Pola Kebiasaan & Energi</span></div>'
        f'<h1 class="page-title">Insight Piko</h1>'
        f'<p class="page-subtitle">Kebiasaan apa yang paling memengaruhi energimu?</p>'
        f"</div>",
        unsafe_allow_html=True,
    )

    # ================= BLOK 1: POLA UTAMA =================
    thinking_img = get_piko_image_html(
        "assets/piko_thinking.png",
        size=130,
        alt_text="Maskot Piko sedang menganalisis pola kebiasaanmu",
    )
    kicker_icon = svg_icon("sparkles", size=15, color="#7B4AA5")

    if not corr["ready"]:
        pct_bar = int(round(corr["progress_ratio"] * 100))
        st.markdown(
            f'<div class="soft-card insight-hero-card piko-tour-insight">'
            f'<div class="insight-hero-grid">'
            f'<div class="insight-avatar">{thinking_img}</div>'
            f'<div class="insight-body">'
            f'<div class="card-kicker">{kicker_icon}<span>Pola Utama</span></div>'
            f'<h3 class="insight-title">Piko masih mengumpulkan data</h3>'
            f'<p class="insight-paragraph">{_md_bold_to_html(corr["summary_text"])}</p>'
            f'{progress_bar_html(corr["logged_days"], corr["min_days"], "Data terkumpul", unit="hari")}'
            f"</div></div></div>",
            unsafe_allow_html=True,
        )
    else:
        top_sentence = _md_bold_to_html(corr["insights"][0]) if corr["insights"] else ""
        st.markdown(
            f'<div class="soft-card insight-hero-card piko-tour-insight">'
            f'<div class="insight-hero-grid">'
            f'<div class="insight-avatar">{thinking_img}</div>'
            f'<div class="insight-body">'
            f'<div class="card-kicker">{kicker_icon}<span>Pola Utama · {corr["logged_days"]} hari data</span></div>'
            f'<h3 class="insight-title">Yang paling memengaruhi energimu</h3>'
            f'<p class="insight-paragraph">{top_sentence}</p>'
            f"</div></div></div>",
            unsafe_allow_html=True,
        )
        with st.expander("Lihat penjelasan lengkap"):
            bullets = "".join(
                f'<li class="insight-bullet-item">{_md_bold_to_html(sentence)}</li>' for sentence in corr["insights"]
            )
            st.markdown(f'<ul class="insight-bullet-list">{bullets}</ul>', unsafe_allow_html=True)

        st.markdown('<div class="pk-gap-sm"></div>', unsafe_allow_html=True)
        factors = corr["factors"]
        top_cols = st.columns(2, gap="medium")
        for i in range(min(2, len(factors))):
            with top_cols[i]:
                st.markdown(_factor_card_html(i, factors[i]), unsafe_allow_html=True)
        if len(factors) > 2:
            with st.expander("Lihat faktor lainnya"):
                rest_cols = st.columns(2, gap="medium")
                for j, factor in enumerate(factors[2:], start=2):
                    with rest_cols[(j - 2) % 2]:
                        st.markdown(_factor_card_html(j, factor), unsafe_allow_html=True)

    st.markdown('<div class="pk-section-gap"></div>', unsafe_allow_html=True)

    # ================= BLOK 2: MISI PIKO =================
    cheering_img = get_piko_image_html(
        mission["image_path"],
        size=110,
        alt_text="Maskot Piko memberi semangat untuk misi minggu ini",
    )
    st.markdown(
        f'<div class="soft-card mission-full-card piko-tour-mission-full">'
        f'<div class="insight-hero-grid">'
        f'<div class="insight-avatar">{cheering_img}</div>'
        f'<div class="insight-body">'
        f'<div class="card-kicker">{svg_icon("target", size=16, color="#7B4AA5")}<span>Misi Piko Minggu Ini</span></div>'
        f'<h3 class="insight-title">{html.escape(mission["title"])}</h3>'
        f'{progress_bar_html(mission["progress_pct"], 100, "Progres misi", value_text=mission["current_stat"], pct_override=mission["progress_pct"] / 100)}'
        f"</div></div></div>",
        unsafe_allow_html=True,
    )
    with st.expander("Lihat detail misi"):
        st.markdown(
            f'<div class="mission-highlight-target">{svg_icon("star_fill", size=15)}'
            f'<span>Target: {html.escape(mission["target"])}</span></div>'
            f'<p class="pk-detail-text" style="margin-top:10px;">{html.escape(mission["reason"])}</p>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="pk-section-gap"></div>', unsafe_allow_html=True)

    # ================= BLOK 3: GRAFIK TREN =================
    chart_svg = svg_icon("chart", size=19, color="#7B4AA5")
    st.markdown(
        f'<h3 class="section-heading">{chart_svg}<span>Tren Energi & Fokus</span></h3>',
        unsafe_allow_html=True,
    )

    if not logs:
        st.info("Belum ada data untuk grafik. Yuk check-in dulu bareng Piko!")
        return

    ctrl_col1, ctrl_col2 = st.columns([1.4, 1.2], gap="medium")
    with ctrl_col1:
        habit_compare = st.selectbox(
            "Bandingkan dengan:",
            options=["Jam Tidur", "Gelas Air", "Olahraga"],
            index=0,
            key="insight_habit_select",
        )
    with ctrl_col2:
        window_days = st.radio(
            "Rentang:",
            options=[7, 14],
            format_func=lambda x: f"{x} catatan",
            horizontal=True,
            index=1,
            key="insight_window_radio",
        )

    df = pd.DataFrame(logs).sort_values("date", ascending=True).tail(window_days).copy()
    df["parsed_date"] = pd.to_datetime(df["date"])
    df["label_date"] = df["parsed_date"].dt.strftime("%d %b")

    fig = _build_trend_chart(df, habit_compare)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
