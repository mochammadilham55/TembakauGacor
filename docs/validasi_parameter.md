# Dasar dan batas ilmiah model air

Data BPS adalah curah hujan bulanan, bukan kelembapan tanah atau evapotranspirasi aktual. FAO Crop Water Needs, tabel 8, memberi Kc tembakau awal 0,35; perkembangan 0,75; pertengahan 1,10; akhir 0,90. Pemetaan ke empat fase aplikasi mengikuti definisi tahap di bab yang sama: 0,35 (persemaian dan pindah tanam, tahap awal "from sowing or transplanting"), 0,75 (vegetatif, tahap perkembangan), 0,90 (panen daun, tahap akhir "until the last day of the harvest; it includes ripening"). Tahap pertengahan 1,10 ("includes flowering") tidak dipakai karena fase pembungaan tidak dimodelkan.

ET0 skenario = 4 mm/hari x 30 hari = 120 mm. Ini asumsi, bukan ET0 terukur Jember. ETc = Kc x ET0. Kebutuhan skenario masing-masing 42, 42, 90, 108 mm per 30 hari. Seluruh hujan diasumsikan tersedia sebagai pendekatan kasar; irigasi, limpasan, simpanan tanah, distribusi hujan dan drainase tidak dihitung. Faktor air = clamp(hujan/ETc, 0, 1); stres kering visual = 1 - faktor air.

Stres basah visual = clamp((hujan - 180)/(450 - 180), 0, 1). Kedua ambang masih heuristik dan tidak boleh diartikan sebagai ambang genangan ilmiah. Vigor visual = 1 - max(stres kering, stres basah). Indeks, kategori, warna, kelayuan dan ukuran piksel masih parameter visual, bukan hasil kalibrasi. Umur fase dan jumlah daun mengikuti sumber pada bagian Referensi; jumlah daun dewasa 36 helai berada pada kisaran 35-40 daun untuk pertumbuhan normal menurut Wulandari dkk. (2025), dan jumlah daun di antara 5 dan 36 helai diinterpolasi linear. Ky FAO total musim 0,9 dicatat sebagai referensi, tidak digunakan untuk menghitung stres bulanan karena Ky menghubungkan defisit ET dengan hasil panen, bukan stres fisiologis. Penelitian Jember 2021 mendukung hubungan hujan dan produksi, tidak memberikan koefisien stres tanaman.

## Referensi
- FAO Crop Water Needs, tabel 8: https://www.fao.org/4/s2022e/s2022e07.htm
- FAO Irrigation Scheduling, tabel 12: https://www.fao.org/4/x5647e/x5647e0e.htm
- Setyoningrum dkk. (2021): https://doi.org/10.25047/agropross.2021.203
- Kandidat referensi morfologi lokal: https://garuda.kemdiktisaintek.go.id/documents/detail/4975076
- Kandidat respons kekeringan: https://doi.org/10.1007/s10725-025-01318-2
- Musim tanam Na-Oogst (akhir kemarau, panen musim hujan): Muktianto & Diartho (2018), Caraka Tani 33(2):116, https://doi.org/10.20961/carakatani.v33i2.20598; Harlianingtyas dkk. (2021), Jurnal Ilmiah Inovasi 21(2):88, https://doi.org/10.25047/jii.v21i2.2615
- Umur fase tembakau cerutu Besuki: bibit 40-45 hari (5 daun, 10-15 cm), siram harian 0-30 HST, petik 47-70 HST: Sholeh (2008), Balittas, https://repository.pertanian.go.id/handle/123456789/15688
- Na-Oogst Antirogo, Jember: tanam 20 Agustus, panen sampai 25 Oktober 2008 (sekitar 66 HST): Nurindah dkk. (2009), Buletin Tanaman Tembakau, Serat & Minyak Industri 1(2):55-68, https://doi.org/10.21082/bultas.v1n2.2009.55-68
- Brouwer & Heibloem: "it is always best to obtain these data locally" (lama tumbuh), https://www.fao.org/4/s2022e/s2022e07.htm
- Genangan menurunkan tinggi tanaman (kualitatif, tanpa ambang mm): Nurhidayati dkk. (2017), Bioscience Research 14(3):575, 580

ET0 4 mm/hari berada dalam kisaran ET0 daerah tropis lembap 3-5 mm/hari (Allen dkk., 1998, FAO-56, https://www.fao.org/4/X0490E/x0490e00.htm). Ambang 180 mm/bulan dekat dengan curah hujan bagi tembakau sekitar 175 mm/bulan (Wahyudi dkk., 2024, https://doi.org/10.5281/zenodo.12742154), dan 450 mm/bulan berada pada kategori hujan bulanan tinggi BMKG (300-500 mm). Ketiganya beserta hujan efektif tetap asumsi model karena belum ada nilai terukur khusus Jember.

Validasi berikutnya memerlukan ET0 lokal, hujan efektif, data tanah dan pengamatan tanaman independen. Referensi kandidat morfologi dan kekeringan belum digunakan sebagai dasar angka.
