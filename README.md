# HeyPiko [ Habit & Energy Pattern Tracker ]

**Kelompok 1 DDP 1 (`kelompok1ddp1-lab-git`) - Asdos Kalfin**
- Anyakarina
- Aurelia Oktavani Wijayanto
- Grivinie Gwynneth Agustin

Aplikasi pelacak kebiasaan dan pola energi harian berbasis Python + Streamlit dengan karakter pendamping **Piko**.

## Struktur Proyek

```text
kelompok1ddp1-lab-git/
├── main.py              # Entry point aplikasi, tema CSS kustom, & routing sebelum/sesudah login
├── auth_manager.py      # Autentikasi lokal (Daftar, Masuk dengan email/username, akun demo)
├── data_manager.py      # Operasi CRUD & validasi data permanen ke data/logs.json
├── piko_engine.py       # Logika state/ekspresi Piko, baterai (%), ikon SVG, & pesan suportif
├── analytics.py         # Analisis korelasi kebiasaan vs energi, konsistensi mingguan, & misi Piko
├── ui/
│   ├── __init__.py
│   ├── components.py    # Komponen visual progres (gelas air, progress bar, ring, checklist 7 hari)
│   ├── home_view.py     # Halaman Landing Page (sebelum login) HeyPiko
│   ├── auth_modal.py    # Popup window Login & Daftar Akun
│   ├── dashboard_view.py
│   ├── checkin_view.py
│   ├── insight_view.py
│   ├── history_view.py
│   ├── tutorial.py      # Dialog panduan singkat 4 langkah (Cara Pakai)
│   ├── tour.py          # Konfigurasi & penyuntik tur interaktif (Demo Web)
│   ├── tour.css
│   └── tour.js
├── assets/              # Ilustrasi ekspresi maskot Piko (charged, steady, sleepy, waiting, dll.)
├── data/
│   └── logs.json        # Penyimpanan data check-in harian
├── .streamlit/
│   └── config.toml      # Konfigurasi tema Streamlit
└── requirements.txt
```

## Cara Menjalankan di Laptop

Jalankan dari folder utama proyek:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run main.py
```

Aplikasi akan terbuka di browser pada `http://localhost:8501`.
