"""Modul manajemen data permanen (CRUD) untuk HeyPiko berbasis file JSON."""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "logs.json"

VALID_CAFFEINE = ("Tidak", "Pagi", "Siang", "Sore-Malam")


def _write_json(logs: List[Dict[str, Any]]) -> None:
    """Menyimpan list log terurut terbaru ke data/logs.json."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    sorted_logs = sorted(logs, key=lambda item: item.get("date", ""), reverse=True)
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(sorted_logs, f, indent=2, ensure_ascii=False)


def validate_log_entry(entry: Dict[str, Any]) -> Dict[str, Any]:
    """Memvalidasi rentang nilai dan menormalisasi struktur satu entri log harian."""
    if not isinstance(entry, dict):
        raise ValueError("Data check-in harus berupa objek dictionary.")

    # 1. Validasi tanggal (YYYY-MM-DD)
    date_str = str(entry.get("date", "")).strip()
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError("Format tanggal tidak valid (gunakan YYYY-MM-DD).") from exc

    # 2. Validasi durasi tidur (0.0 - 12.0 jam)
    try:
        sleep_hours = round(float(entry.get("sleep_hours", 0.0)), 1)
    except (TypeError, ValueError) as exc:
        raise ValueError("Durasi tidur harus berupa angka.") from exc
    if not (0.0 <= sleep_hours <= 12.0):
        raise ValueError("Durasi tidur harus berada di rentang 0 hingga 12 jam.")

    # 3. Validasi jam mulai tidur (HH:MM)
    bedtime = str(entry.get("bedtime", "23:00")).strip()
    try:
        parsed_time = datetime.strptime(bedtime, "%H:%M")
        bedtime = parsed_time.strftime("%H:%M")
    except ValueError as exc:
        raise ValueError("Format jam mulai tidur tidak valid (gunakan HH:MM).") from exc

    # 4. Validasi gelas air (0 - 15 gelas)
    try:
        water_glasses = int(entry.get("water_glasses", 0))
    except (TypeError, ValueError) as exc:
        raise ValueError("Jumlah gelas air harus berupa bilangan bulat.") from exc
    if not (0 <= water_glasses <= 15):
        raise ValueError("Jumlah gelas air harus berada di rentang 0 hingga 15 gelas.")

    # 5. Validasi olahraga & durasi menit
    exercise = bool(entry.get("exercise", False))
    try:
        raw_minutes = int(entry.get("exercise_minutes", 0))
    except (TypeError, ValueError) as exc:
        raise ValueError("Durasi olahraga harus berupa angka menit.") from exc

    if not exercise:
        exercise_minutes = 0
    else:
        if not (1 <= raw_minutes <= 360):
            raise ValueError("Durasi olahraga saat memilih 'Ya' harus antara 1 hingga 360 menit.")
        exercise_minutes = raw_minutes

    # 6. Validasi waktu konsumsi kafein
    caffeine = str(entry.get("caffeine", "Tidak")).strip()
    if caffeine not in VALID_CAFFEINE:
        raise ValueError(f"Pilihan kafein harus salah satu dari: {', '.join(VALID_CAFFEINE)}.")

    # 7. Validasi level energi & fokus (1 - 5)
    try:
        energy = int(entry.get("energy", 3))
        focus = int(entry.get("focus", 3))
    except (TypeError, ValueError) as exc:
        raise ValueError("Level energi dan fokus harus berupa bilangan bulat 1–5.") from exc

    if not (1 <= energy <= 5):
        raise ValueError("Level energi harus berada di rentang 1 hingga 5.")
    if not (1 <= focus <= 5):
        raise ValueError("Level fokus harus berada di rentang 1 hingga 5.")

    # 8. Catatan opsional
    note = str(entry.get("note", "") or "").strip()

    return {
        "date": date_str,
        "sleep_hours": sleep_hours,
        "bedtime": bedtime,
        "water_glasses": water_glasses,
        "exercise": exercise,
        "exercise_minutes": exercise_minutes,
        "caffeine": caffeine,
        "energy": energy,
        "focus": focus,
        "note": note,
    }


def generate_dummy_data() -> List[Dict[str, Any]]:
    """Membuat 10 hari terakhir data kebiasaan realistis dan menyimpannya ke data/logs.json."""
    today = date.today()

    templates = [
        {
            "days_ago": 1,
            "sleep_hours": 7.5,
            "bedtime": "23:00",
            "water_glasses": 8,
            "exercise": True,
            "exercise_minutes": 30,
            "caffeine": "Pagi",
            "energy": 5,
            "focus": 5,
            "note": "Habis lari pagi sebentar, siang kuliah & nugas gak ngantuk sama sekali!",
        },
        {
            "days_ago": 2,
            "sleep_hours": 5.5,
            "bedtime": "01:30",
            "water_glasses": 4,
            "exercise": False,
            "exercise_minutes": 0,
            "caffeine": "Sore-Malam",
            "energy": 2,
            "focus": 2,
            "note": "Kejar deadline sampai larut & sempat ngopi jam 5 sore, badan agak lemas.",
        },
        {
            "days_ago": 3,
            "sleep_hours": 7.0,
            "bedtime": "23:30",
            "water_glasses": 7,
            "exercise": False,
            "exercise_minutes": 0,
            "caffeine": "Pagi",
            "energy": 4,
            "focus": 4,
            "note": "Tidur cukup lumayan bantu jaga fokus pas kelas pagi.",
        },
        {
            "days_ago": 4,
            "sleep_hours": 6.0,
            "bedtime": "00:45",
            "water_glasses": 5,
            "exercise": False,
            "exercise_minutes": 0,
            "caffeine": "Siang",
            "energy": 3,
            "focus": 3,
            "note": "Jadwal cukup padat hari ini tapi energi masih cukup stabil.",
        },
        {
            "days_ago": 5,
            "sleep_hours": 8.0,
            "bedtime": "22:45",
            "water_glasses": 8,
            "exercise": True,
            "exercise_minutes": 35,
            "caffeine": "Tidak",
            "energy": 5,
            "focus": 4,
            "note": "Tidur lebih awal + jalan cepat sore, bangun berasa segar banget.",
        },
        {
            "days_ago": 6,
            "sleep_hours": 5.0,
            "bedtime": "01:45",
            "water_glasses": 3,
            "exercise": False,
            "exercise_minutes": 0,
            "caffeine": "Sore-Malam",
            "energy": 1,
            "focus": 2,
            "note": "Lupa minum air karena rapat estafet seharian, sore agak pusing.",
        },
        {
            "days_ago": 7,
            "sleep_hours": 7.5,
            "bedtime": "23:15",
            "water_glasses": 7,
            "exercise": True,
            "exercise_minutes": 25,
            "caffeine": "Pagi",
            "energy": 4,
            "focus": 4,
            "note": "Stretching & workout ringan di kamar bikin mood naik.",
        },
        {
            "days_ago": 8,
            "sleep_hours": 6.5,
            "bedtime": "00:15",
            "water_glasses": 6,
            "exercise": False,
            "exercise_minutes": 0,
            "caffeine": "Pagi",
            "energy": 3,
            "focus": 3,
            "note": "Ritme kerja normal, habis makan siang sempat menguap dikit.",
        },
        {
            "days_ago": 9,
            "sleep_hours": 5.5,
            "bedtime": "01:15",
            "water_glasses": 4,
            "exercise": False,
            "exercise_minutes": 0,
            "caffeine": "Sore-Malam",
            "energy": 2,
            "focus": 2,
            "note": "Ngopi kemalaman bikin tidur kurang pulas.",
        },
        {
            "days_ago": 10,
            "sleep_hours": 8.0,
            "bedtime": "22:30",
            "water_glasses": 9,
            "exercise": True,
            "exercise_minutes": 40,
            "caffeine": "Tidak",
            "energy": 5,
            "focus": 5,
            "note": "Istirahat berkualitas dan olahraga pagi bikin fokus seharian.",
        },
    ]

    dummy_logs: List[Dict[str, Any]] = []
    for item in templates:
        entry_date = (today - timedelta(days=item["days_ago"])).strftime("%Y-%m-%d")
        payload = {k: v for k, v in item.items() if k != "days_ago"}
        payload["date"] = entry_date
        dummy_logs.append(validate_log_entry(payload))

    dummy_logs.sort(key=lambda x: x["date"], reverse=True)
    _write_json(dummy_logs)
    return dummy_logs


def load_logs() -> List[Dict[str, Any]]:
    """Memuat seluruh log terurut dari tanggal terbaru; otomatis buat dummy data jika file belum ada/rusak."""
    if not DATA_FILE.exists() or DATA_FILE.stat().st_size == 0:
        return generate_dummy_data()

    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            raw_data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return generate_dummy_data()

    if not isinstance(raw_data, list):
        return generate_dummy_data()

    if len(raw_data) == 0:
        return []

    valid_logs: List[Dict[str, Any]] = []
    seen_dates = set()
    for item in raw_data:
        try:
            cleaned = validate_log_entry(item)
            if cleaned["date"] not in seen_dates:
                seen_dates.add(cleaned["date"])
                valid_logs.append(cleaned)
        except ValueError:
            continue

    if not valid_logs:
        return generate_dummy_data()

    valid_logs.sort(key=lambda x: x["date"], reverse=True)
    return valid_logs


def save_log(entry: Dict[str, Any]) -> Dict[str, Any]:
    """Menyimpan atau menimpa entri log berdasarkan tanggal (anti-duplikat)."""
    cleaned = validate_log_entry(entry)

    existing_logs: List[Dict[str, Any]] = []
    if DATA_FILE.exists() and DATA_FILE.stat().st_size > 0:
        try:
            with DATA_FILE.open("r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, list):
                existing_logs = loaded
        except (json.JSONDecodeError, OSError):
            existing_logs = []

    updated = False
    new_logs: List[Dict[str, Any]] = []
    for item in existing_logs:
        if isinstance(item, dict) and item.get("date") == cleaned["date"]:
            if not updated:
                new_logs.append(cleaned)
                updated = True
        else:
            new_logs.append(item)

    if not updated:
        new_logs.append(cleaned)

    _write_json(new_logs)
    return cleaned


def delete_log(date_str: str) -> bool:
    """Menghapus entri log berdasarkan string tanggal (YYYY-MM-DD)."""
    if not DATA_FILE.exists() or DATA_FILE.stat().st_size == 0:
        return False

    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            existing_logs = json.load(f)
    except (json.JSONDecodeError, OSError):
        return False

    if not isinstance(existing_logs, list):
        return False

    filtered = [
        item for item in existing_logs
        if not (isinstance(item, dict) and item.get("date") == date_str)
    ]

    if len(filtered) == len(existing_logs):
        return False

    _write_json(filtered)
    return True


def get_log_by_date(date_str: str) -> Optional[Dict[str, Any]]:
    """Mengambil satu entri log berdasarkan tanggal (YYYY-MM-DD), atau None jika tidak ditemukan."""
    for log in load_logs():
        if log.get("date") == date_str:
            return log
    return None
