Panduan Aset Gambar Maskot Piko (Folder assets/)
================================================

Seluruh gambar 3D clay maskot Piko dari `assets/Piko Assets/` telah dipetakan dan dioptimalkan secara otomatis ke nama file standar berikut:

1. Logo & Identitas
   - piko_logo.png         -> Logo kecil Piko di tab browser, header sidebar, dan footer

2. Status Harian (Dashboard Hero Card)
   - piko_waiting.png      -> Saat belum check-in hari ini (Piko melambai menyapa)
   - piko_charged.png      -> Energi 4–5 (Super Charged)
   - piko_steady.png       -> Energi 3 (Steady / Normal)
   - piko_sleepy.png       -> Energi 1–2 (Low Battery)

3. Ekspresi Kontekstual (Override otomatis jika kebiasaan menonjol)
   - piko_thirsty.png      -> Minum air < 4 gelas
   - piko_caffeinated.png  -> Konsumsi kafein pada "Sore-Malam"
   - piko_sporty.png       -> Olahraga = Ya (True) dan energi >= 3
   - piko_focused.png      -> Fokus >= 4 dan energi >= 3

4. Momen & Halaman Lain
   - piko_celebrate.png    -> Setelah simpan check-in atau badge Super Konsisten (6–7 hari)
   - piko_thinking.png     -> Halaman Insight & Grafik (termasuk saat data < 3 hari)
   - piko_cheering.png     -> Kartu "Misi Piko Minggu Ini" / Flexible Streak

Catatan:
Jika Anda mengganti salah satu file PNG di atas dengan gambar baru yang berlatar tidak transparan (mis. putih/krem polos), `piko_engine.py` akan mendeteksi dan menyatukan latarnya secara otomatis.
