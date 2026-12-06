"""Modul analitik pola kebiasaan vs energi, Weekly Consistency Score, dan Misi Piko Minggu Ini."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Dict, List

INDONESIAN_DAYS_SHORT = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]


def _mean(values: List[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _evaluate_factor(
    key: str,
    title: str,
    group_a_label: str,
    group_a_energies: List[float],
    group_b_label: str,
    group_b_energies: List[float],
    is_inverse_habit: bool = False,
) -> Dict[str, Any]:
    """Menghitung rata-rata bersyarat (conditional average) & selisih persentase satu faktor."""
    computable = len(group_a_energies) > 0 and len(group_b_energies) > 0
    avg_a = round(_mean(group_a_energies), 2) if group_a_energies else 0.0
    avg_b = round(_mean(group_b_energies), 2) if group_b_energies else 0.0

    if computable and avg_b > 0:
        diff = round(avg_a - avg_b, 2)
        pct_diff = round(((avg_a - avg_b) / avg_b) * 100.0, 1)
    else:
        diff = 0.0
        pct_diff = 0.0

    return {
        "key": key,
        "title": title,
        "group_a_label": group_a_label,
        "group_b_label": group_b_label,
        "count_a": len(group_a_energies),
        "count_b": len(group_b_energies),
        "avg_a": avg_a,
        "avg_b": avg_b,
        "diff": diff,
        "pct_diff": pct_diff,
        "abs_pct": abs(pct_diff),
        "computable": computable,
        "is_inverse_habit": is_inverse_habit,
    }


def _format_factor_sentence(factor: Dict[str, Any], rank: int) -> str:
    """Merangkai kalimat insight santai berbahasa Indonesia dari hasil faktor korelasi."""
    key = factor["key"]
    pct = factor["pct_diff"]
    abs_pct = abs(pct)
    avg_a = factor["avg_a"]
    avg_b = factor["avg_b"]

    if key == "sleep":
        if pct >= 5:
            return (
                f"Saat kamu tidur ≥ 7 jam, rata-rata energimu naik ke **{avg_a}/5** dibanding "
                f"**{avg_b}/5** saat tidur < 7 jam (**+{abs_pct:.0f}%** lebih bertenaga)."
            )
        if pct <= -5:
            return (
                f"Uniknya di catatanmu, hari dengan tidur ≥ 7 jam punya rata-rata energi **{avg_a}/5** "
                f"vs **{avg_b}/5** saat < 7 jam (**{pct:.0f}%**)—coba cek juga jam mulai tidurmu ya."
            )
        return f"Durasi tidur ≥ 7 jam vs < 7 jam masih menunjukkan level energi yang mirip (**{avg_a}/5** vs **{avg_b}/5**)."

    if key == "exercise":
        if pct >= 5:
            return (
                f"Hari saat kamu sempat olahraga bikin energi rata-ratamu tembus **{avg_a}/5**, "
                f"lebih tinggi **+{abs_pct:.0f}%** dibanding hari tanpa olahraga (**{avg_b}/5**)."
            )
        if pct <= -5:
            return (
                f"Saat olahraga, energimu tercatat **{avg_a}/5** vs **{avg_b}/5** saat tidak olahraga (**{pct:.0f}%**)—"
                f"pastikan intensitasnya tetap santai biar gak kecapekan ya!"
            )
        return f"Olahraga maupun istirahat aktif memberi energi yang cukup seimbang sejauh ini (**{avg_a}/5** vs **{avg_b}/5**)."

    if key == "water":
        if pct >= 5:
            return (
                f"Minum air ≥ 6 gelas menjaga energimu di **{avg_a}/5** (**+{abs_pct:.0f}%** lebih segar "
                f"dibanding saat minum < 6 gelas yang rata-ratanya **{avg_b}/5**)."
            )
        if pct <= -5:
            return (
                f"Catatan minum ≥ 6 gelas memiliki rata-rata energi **{avg_a}/5** dibanding **{avg_b}/5** saat < 6 gelas."
            )
        return f"Asupan air ≥ 6 gelas vs < 6 gelas masih punya rata-rata energi yang berdekatan (**{avg_a}/5** vs **{avg_b}/5**)."

    # key == "caffeine" (Sore-Malam vs Tidak/Pagi)
    if pct <= -5:
        return (
            f"Ngopi di waktu Sore–Malam cenderung diikuti energi lebih rendah (**{avg_a}/5**) dibanding "
            f"saat Tidak/Pagi (**{avg_b}/5**, selisih **{pct:.0f}%**)."
        )
    if pct >= 5:
        return (
            f"Di hari kamu ngopi Sore–Malam, energimu tercatat **{avg_a}/5** vs **{avg_b}/5** saat Tidak/Pagi (**+{abs_pct:.0f}%**), "
            f"tapi tetap jaga supaya gak mengganggu jam tidur malammu ya."
        )
    return f"Waktu ngopi Sore–Malam vs Tidak/Pagi belum menunjukkan perbedaan energi yang besar (**{avg_a}/5** vs **{avg_b}/5**)."


def calculate_correlations(logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Menghitung korelasi bersyarat antara 4 kebiasaan utama dan level energi.
    Jika data < 3 hari, mengembalikan ready=False beserta sisa hari yang dibutuhkan.
    """
    unique_by_date: Dict[str, Dict[str, Any]] = {}
    for entry in logs:
        d = entry.get("date")
        if d and d not in unique_by_date:
            unique_by_date[d] = entry

    clean_logs = list(unique_by_date.values())
    logged_days = len(clean_logs)
    min_days = 3

    if logged_days < min_days:
        days_needed = min_days - logged_days
        return {
            "ready": False,
            "logged_days": logged_days,
            "min_days": min_days,
            "days_needed": days_needed,
            "progress_ratio": round(logged_days / min_days, 2),
            "factors": [],
            "insights": [],
            "summary_text": (
                f"Piko baru mengumpulkan **{logged_days} hari** catatan nih. "
                f"Yuk isi **{days_needed} hari lagi** supaya Piko bisa menemukan pola kebiasaan "
                f"yang paling ngaruh ke baterai harianmu!"
            ),
        }

    # 1. Tidur >= 7 jam vs < 7 jam
    sleep_good = [float(x["energy"]) for x in clean_logs if float(x.get("sleep_hours", 0)) >= 7.0]
    sleep_less = [float(x["energy"]) for x in clean_logs if float(x.get("sleep_hours", 0)) < 7.0]

    # 2. Olahraga Ya vs Tidak
    ex_yes = [float(x["energy"]) for x in clean_logs if bool(x.get("exercise", False))]
    ex_no = [float(x["energy"]) for x in clean_logs if not bool(x.get("exercise", False))]

    # 3. Air >= 6 gelas vs < 6 gelas
    water_good = [float(x["energy"]) for x in clean_logs if int(x.get("water_glasses", 0)) >= 6]
    water_less = [float(x["energy"]) for x in clean_logs if int(x.get("water_glasses", 0)) < 6]

    # 4. Kafein Sore-Malam vs Tidak/Pagi
    caf_late = [float(x["energy"]) for x in clean_logs if str(x.get("caffeine", "")) == "Sore-Malam"]
    caf_early = [
        float(x["energy"])
        for x in clean_logs
        if str(x.get("caffeine", "")) in ("Tidak", "Pagi")
    ]

    factors = [
        _evaluate_factor(
            key="sleep",
            title="Tidur Cukup (≥ 7 Jam vs < 7 Jam)",
            group_a_label="Tidur ≥ 7 jam",
            group_a_energies=sleep_good,
            group_b_label="Tidur < 7 jam",
            group_b_energies=sleep_less,
        ),
        _evaluate_factor(
            key="exercise",
            title="Olahraga Harian (Ya vs Tidak)",
            group_a_label="Olahraga",
            group_a_energies=ex_yes,
            group_b_label="Tanpa olahraga",
            group_b_energies=ex_no,
        ),
        _evaluate_factor(
            key="water",
            title="Asupan Air Putih (≥ 6 Gelas vs < 6 Gelas)",
            group_a_label="Minum ≥ 6 gelas",
            group_a_energies=water_good,
            group_b_label="Minum < 6 gelas",
            group_b_energies=water_less,
        ),
        _evaluate_factor(
            key="caffeine",
            title="Waktu Kafein (Sore–Malam vs Tidak/Pagi)",
            group_a_label="Sore–Malam",
            group_a_energies=caf_late,
            group_b_label="Tidak / Pagi",
            group_b_energies=caf_early,
            is_inverse_habit=True,
        ),
    ]

    # Urutkan dari dampak persentase terbesar
    factors.sort(key=lambda item: (1 if item["computable"] else 0, item["abs_pct"]), reverse=True)

    computable_factors = [f for f in factors if f["computable"]]
    sentences: List[str] = []

    if not computable_factors:
        sentences.append(
            f"Dari {logged_days} hari catatanmu, pola kebiasaanmu masih sangat seragam setiap harinya."
        )
        sentences.append(
            "Terus lanjutkan check-in harian supaya Piko bisa membandingkan variasi hari santai dan hari sibukmu ya!"
        )
    else:
        sentences.append(_format_factor_sentence(computable_factors[0], rank=1))
        if len(computable_factors) >= 2:
            sentences.append("Selain itu, " + _format_factor_sentence(computable_factors[1], rank=2)[0].lower() + _format_factor_sentence(computable_factors[1], rank=2)[1:])
        sentences.append(
            "Fokus jaga 1 kebiasaan teratas ini dulu aja minggu ini, perubahan kecil tapi konsisten jauh lebih awet!"
        )

    return {
        "ready": True,
        "logged_days": logged_days,
        "min_days": min_days,
        "days_needed": 0,
        "progress_ratio": 1.0,
        "factors": factors,
        "insights": sentences,
        "summary_text": " ".join(sentences),
    }


def get_weekly_consistency(logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Menghitung Weekly Consistency Score dalam 7 hari kalender terakhir:
    jumlah hari unik terisi (X/7), persentase, badge, dan list status visual 7 hari.
    """
    today = date.today()
    log_map: Dict[str, Dict[str, Any]] = {}
    for item in logs:
        d = item.get("date")
        if d and d not in log_map:
            log_map[d] = item

    days_status: List[Dict[str, Any]] = []
    filled_days = 0

    for offset in range(6, -1, -1):
        target_date = today - timedelta(days=offset)
        d_str = target_date.strftime("%Y-%m-%d")
        matched = log_map.get(d_str)
        is_filled = matched is not None
        if is_filled:
            filled_days += 1

        days_status.append(
            {
                "date": d_str,
                "day_short": INDONESIAN_DAYS_SHORT[target_date.weekday()],
                "day_num": target_date.strftime("%d/%m"),
                "filled": is_filled,
                "is_today": offset == 0,
                "energy": int(matched["energy"]) if is_filled else None,
            }
        )

    percentage = round((filled_days / 7) * 100)

    if filled_days >= 6:
        badge = "Super Konsisten"
        badge_color = "#7B4AA5"
        badge_bg = "#FFD23F"
        badge_text_color = "#3F1D58"
        mascot_image = "assets/piko_celebrate.png"
        support_msg = "Luar biasa! Kamu hampir gak pernah absen nyapa Piko minggu ini."
    elif filled_days >= 4:
        badge = "Ritme Stabil"
        badge_color = "#A062C8"
        badge_bg = "#F9B8C2"
        badge_text_color = "#3F1D58"
        mascot_image = "assets/piko_cheering.png"
        support_msg = "Flexible streak yang sehat! Bolong sehari-dua hari itu wajar, ritmemu tetap terjaga."
    elif filled_days >= 1:
        badge = "Baru Memulai"
        badge_color = "#A062C8"
        badge_bg = "#E6C6F7"
        badge_text_color = "#3F1D58"
        mascot_image = "assets/piko_cheering.png"
        support_msg = "Langkah awal yang bagus! Tambah 1 check-in singkat lagi hari ini yuk."
    else:
        badge = "Yuk Mulai Lagi"
        badge_color = "#7B4AA5"
        badge_bg = "#EFE1FA"
        badge_text_color = "#3F1D58"
        mascot_image = "assets/piko_waiting.png"
        support_msg = "Minggu baru, lembaran baru! Gak ada kata terlambat buat mulai check-in hari ini."

    return {
        "filled_days": filled_days,
        "total_days": 7,
        "score_label": f"{filled_days}/7 hari",
        "percentage": percentage,
        "badge": badge,
        "badge_color": badge_color,
        "badge_bg": badge_bg,
        "badge_text_color": badge_text_color,
        "mascot_image": mascot_image,
        "support_message": support_msg,
        "days_status": days_status,
    }


def get_weekly_mission(logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Rule-based engine pencari metrik kebiasaan terlemah 7 hari terakhir
    dengan memprioritaskan kebiasaan yang korelasinya paling tinggi terhadap energi.
    """
    today = date.today()
    seven_days_ago_str = (today - timedelta(days=6)).strftime("%Y-%m-%d")
    today_str = today.strftime("%Y-%m-%d")

    recent_logs = [
        item for item in logs
        if seven_days_ago_str <= str(item.get("date", "")) <= today_str
    ]
    if not recent_logs and logs:
        recent_logs = logs[:7]

    if not recent_logs:
        return {
            "habit_key": "checkin",
            "title": "Mulai Kenali Pola Energimu",
            "target": "Lakukan check-in singkat minimal 3 hari minggu ini",
            "reason": "Belum ada data minggu ini—yuk mulai catat kebiasaanmu tanpa beban!",
            "current_stat": "0/3 hari tercapai",
            "progress_pct": 0,
            "image_path": "assets/piko_cheering.png",
        }

    total = len(recent_logs)
    good_sleep_days = sum(1 for x in recent_logs if float(x.get("sleep_hours", 0)) >= 7.0)
    good_water_days = sum(1 for x in recent_logs if int(x.get("water_glasses", 0)) >= 6)
    exercise_days = sum(1 for x in recent_logs if bool(x.get("exercise", False)))
    late_caffeine_days = sum(1 for x in recent_logs if str(x.get("caffeine", "")) == "Sore-Malam")
    calm_caffeine_days = total - late_caffeine_days

    # Hitung tingkat kelemahan tiap metrik (0.0 = sudah sangat baik, 1.0 = paling butuh perhatian)
    weakness_map: Dict[str, float] = {
        "sleep": max(0.0, (total - good_sleep_days) / total),
        "water": max(0.0, (total - good_water_days) / total),
        "exercise": max(0.0, (3 - min(3, exercise_days)) / 3.0),
        "caffeine": max(0.0, late_caffeine_days / total) if late_caffeine_days >= 1 else 0.0,
    }

    # Ambil bobot dampak korelasi terhadap energi
    corr_data = calculate_correlations(logs)
    impact_map: Dict[str, float] = {"sleep": 10.0, "water": 8.0, "exercise": 9.0, "caffeine": 7.0}
    if corr_data["ready"]:
        for factor in corr_data["factors"]:
            if factor["computable"]:
                impact_map[factor["key"]] = factor["abs_pct"]

    # Kandidat kebiasaan yang masih punya ruang perbaikan (weakness >= 0.25)
    candidates = [k for k, w in weakness_map.items() if w >= 0.25]
    if not candidates:
        candidates = list(weakness_map.keys())

    # Prioritaskan korelasi tertinggi terhadap energi (dengan bobot kelemahan sebagai pengimbang)
    chosen_key = max(
        candidates,
        key=lambda k: (round(impact_map.get(k, 0.0) * (0.6 + 0.4 * weakness_map[k]), 2), weakness_map[k]),
    )

    impact_badge = (
        f"Dampak ke energimu: {impact_map[chosen_key]:.0f}%"
        if corr_data["ready"] and impact_map.get(chosen_key, 0) > 0
        else "Prioritas kebiasaan minggu ini"
    )

    if chosen_key == "sleep":
        target_goal = max(4, min(6, good_sleep_days + 2))
        pct = min(100, round((good_sleep_days / target_goal) * 100))
        return {
            "habit_key": "sleep",
            "title": "Misi Tidur Berkualitas",
            "target": f"Tidur minimal 7 jam di {target_goal} hari minggu ini (coba rebahan sebelum 23:30)",
            "reason": (
                f"Dalam {total} catatan terakhir, kamu baru tidur ≥ 7 jam di {good_sleep_days} hari. "
                f"({impact_badge})"
            ),
            "current_stat": f"{good_sleep_days}/{target_goal} hari tidur ≥ 7 jam",
            "progress_pct": pct,
            "image_path": "assets/piko_cheering.png",
        }

    if chosen_key == "water":
        target_goal = max(4, min(6, good_water_days + 2))
        pct = min(100, round((good_water_days / target_goal) * 100))
        return {
            "habit_key": "water",
            "title": "Misi Hidrasi Segar",
            "target": f"Minum minimal 6–8 gelas air putih di {target_goal} hari minggu ini",
            "reason": (
                f"Baru {good_water_days} dari {total} hari terakhir yang mencapai 6 gelas air. "
                f"Siapkan botol minum di meja kerja/belajarmu ya! ({impact_badge})"
            ),
            "current_stat": f"{good_water_days}/{target_goal} hari minum ≥ 6 gelas",
            "progress_pct": pct,
            "image_path": "assets/piko_cheering.png",
        }

    if chosen_key == "exercise":
        target_goal = 3
        pct = min(100, round((exercise_days / target_goal) * 100))
        return {
            "habit_key": "exercise",
            "title": "Misi Gerak Aktif 20 Menit",
            "target": "Sempatkan olahraga ringan / jalan cepat minimal 20 menit sebanyak 3x minggu ini",
            "reason": (
                f"Minggu ini kamu tercatat olahraga {exercise_days}x. Gerak ringan sebentar aja "
                f"terbukti bantu dongkrak fokus & mood harianmu! ({impact_badge})"
            ),
            "current_stat": f"{exercise_days}/{target_goal} sesi olahraga minggu ini",
            "progress_pct": pct,
            "image_path": "assets/piko_cheering.png",
        }

    # chosen_key == "caffeine"
    target_goal = max(4, min(6, total))
    pct = min(100, round((calm_caffeine_days / target_goal) * 100))
    return {
        "habit_key": "caffeine",
        "title": "Misi Kafein Ramah Tidur",
        "target": f"Cukupkan kopi/teh berkafein maksimal sampai siang hari di {target_goal} hari minggu ini",
        "reason": (
            f"Ada {late_caffeine_days} hari dengan kafein Sore–Malam minggu ini yang berisiko "
            f"mengganggu kualitas istirahat malammu. ({impact_badge})"
        ),
        "current_stat": f"{calm_caffeine_days}/{target_goal} hari bebas kafein sore-malam",
        "progress_pct": pct,
        "image_path": "assets/piko_cheering.png",
    }
