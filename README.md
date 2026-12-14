# TembakauGacor

Simulasi pertumbuhan tanaman tembakau berdasarkan curah hujan (Flask + Pycairo).

## Langkah pemasangan

1. Pastikan Python 3.10 atau lebih baru sudah terpasang.

2. Unduh repositori, lalu masuk ke foldernya:
   ```bash
   git clone https://github.com/mochammadilham55/TembakauGacor.git
   cd TembakauGacor
   ```
   Tanpa Git: buka halaman repositori, klik **Code > Download ZIP**, ekstrak, lalu buka folder hasil ekstrak di terminal.

3. Pasang library yang dibutuhkan:
   ```bash
   pip install -r requirements.txt
   ```
   Di Linux, pasang dulu `sudo apt install libcairo2-dev pkg-config python3-dev`.

4. Jalankan aplikasi:
   ```bash
   python app.py
   ```

5. Buka http://127.0.0.1:5000 di browser. Halaman simulasi ada di http://127.0.0.1:5000/simulasi.

Untuk menghentikan aplikasi, tekan `Ctrl+C` di terminal.
