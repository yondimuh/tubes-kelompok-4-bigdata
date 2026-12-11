# Prediksi G_Ic propagation, DCB Mode I interlaminar

MT5022 Informatika Material dan Data Besar, Kelompok 4.

## Hasil singkat

Pada 200 baris pilihan, model sedikit lebih baik daripada menebak nilai median. Keunggulan itu bergantung pada baris yang dipakai.

| MAE pada jurnal yang tidak dilatih (J/m²) | Random Forest | Tebakan median |
|---|---|---|
| 200 baris dipilih, rata-rata 20 ulangan | 395 | 485 |
| 200 baris, pemilihan model ikut diuji (bersarang) | 440 | 504 |
| Hanya baris terverifikasi (34 baris, 5 jurnal) | 470 | 421 |
| Semua 349 baris layak | 749 | 747 |
| 343 baris layak tanpa sumber ekstrem S32 | 563 | 620 |

Model terbaik: Random Forest, fitur inti, target asli.
Per fold (5 fold): MAE 396 ± 94 (median 504 ± 155), RMSE 510 ± 150 (median 617 ± 189).

MAE yang lebih kecil daripada versi 171 baris (842) terutama karena rentang datanya lebih sempit (maksimum 2.854, dulu 11.789), bukan karena modelnya lebih pintar. Jangan membandingkan kedua angka itu sebagai kemajuan model.

## Data

- 500 baris mentah, 41 di antaranya bertanda terverifikasi di spreadsheet.
- Dibuang: 3 ganda, 4 satuan tidak pasti, 144 tanpa G_Ic propagation. Sisa 349 baris layak dari 73 sumber.
- Dipakai 200 baris dari 40 sumber: **34 terverifikasi, 166 belum**.
- 86 dari 200 baris diekstrak dengan AI (T4-202 ke atas) dan perlu dicek ulang ke PDF.
- Spreadsheet asli tidak diubah.

### Cara memilih 200 baris

Aturannya tidak melihat nilai G_Ic maupun hasil model.

1. Baris terverifikasi lebih dulu (34 baris).
2. Lalu baris yang cara pengambilan nilai propagation-nya jelas dan tanpa catatan keraguan (166 dari 175).
3. Di dalam satu tingkat, bergiliran antar jurnal; baris yang kolomnya lebih lengkap lebih dulu.

Catatan jujur: penyusun aturan (asisten AI) sudah tahu sumber S32 bernilai ekstrem ketika menulisnya. Karena itu hasil pada semua 349 baris juga dilaporkan.


## Isi folder

| Lokasi | Isi |
|---|---|
| `Presentasi_Kel4_GIc_DCB.pptx` | Slide presentasi (8 slide, ada catatan pembicara) |
| `TANYA_JAWAB.md` | Pertanyaan yang mungkin muncul dan jawabannya |
| `tubes_gic_dcb.ipynb` | Notebook yang sudah dijalankan |
| `gic_model.py` | Daftar fitur dan pipeline, dipakai notebook dan demo |
| `app.py`, `run.bat` | Demo Streamlit |
| `data/Dataset_200_Kel4_GIc_DCB.xlsx` | **Dataset untuk dikumpulkan**: 200 baris dengan kolom asli spreadsheet. Daftar sumbernya di `outputs/daftar_sumber.csv` |
| `data/data_bersih.csv` | 200 baris yang sama, versi olahan untuk model |
| `data/data_semua_layak.csv` | 349 baris layak, dengan tingkat mutu dan penanda dipilih |
| `data/*_mentah.xlsx` | Spreadsheet terbaru; `*_mentah_v1.xlsx` versi lama |
| `outputs/` | Grafik, tabel metrik, log pembersihan, daftar sumber |

## Menjalankan

Demo: klik dua kali `run.bat`. Perlu Python 3.11 atau lebih baru dan internet pada pemakaian pertama.
`run.bat` belum diuji di Windows; coba sekali sebelum hari presentasi.

Notebook:

```
pip install -r requirements.txt jupyter
jupyter notebook tubes_gic_dcb.ipynb
```
