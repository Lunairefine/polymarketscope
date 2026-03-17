# PolymarketScope: Systematic Prediction Market Scalping Engine

# **⚠️ JANGAN MENCOBA PROGRAM INI JIKA TIDAK BISA MEMBACA KODE ⚠️**

> **Peringatan:** Jangan langsung menggunakan program ini tanpa pengetahuan. Ini hanya prototype uji coba. Tidak disarankan untuk menggunakan jika tidak mengerti atau hanya untuk mencari keuntungan semata tanpa memahami risiko teknis yang ada.

PolymarketScope adalah framework trading dan analisis frekuensi tinggi untuk pasar prediksi biner Polymarket, yang berfokus pada pergerakan harga Bitcoin secara real-time pada Timeframe 5 Menit.

## Fitur Utama
- **Canine-Elite v2.7 Algorithm:** Strategi momentum scalping otomatis yang menganalisis pola candle 1-menit BTC-USD dan spike volume.
- **Automated Execution:** Integrasi penuh dengan Polymarket CLOB (Central Limit Order Book) untuk penempatan order cepat.
- **Risk Management:** Verifikasi saldo otomatis, penguncian jendela trade (window locks), dan pencegahan order ganda.
- **Data Pipeline:** Pengambilan riwayat trade Polymarket dan data harga real-time Coinbase secara otomatis.
- **Settlement Tracking:** Pemantauan otomatis penyelesaian pasar (resolution) dengan laporan PnL real-time.

## Struktur Proyek
- `polymarket_engine/`: Direktori utama mesin trading.
  - `run.py`: Pintu utama (Unified CLI) untuk semua operasi.
  - `src/`: Implementasi inti (logika bot, klien API, alat analisis).
  - `data/`: Penyimpanan lokal untuk riwayat trade dan persistensi status.
- `audit.md`: Laporan audit teknis dan status kesehatan sistem.
- `mechaV2.md`: Dokumentasi mendalam mekanisme trading dan alur strategi.
- `report.md`: Analisis strategi historis dan temuan reverse-engineering.

## Persiapan & Penggunaan

### 1. Konfigurasi Lingkungan
Buat file `.env` di dalam folder `polymarket_engine/` (salin dari `.env.example`) dan isi variabel berikut:
```env
PrivateKeys=YOUR_PRIVATE_KEY
FUNDER=YOUR_WALLET_ADDRESS
```

### 2. Instalasi
Instal semua dependensi yang diperlukan:
```bash
python polymarket_engine/run.py setup
```

### 3. Pengambilan Data
Ambil data riwayat transaksi dan data pasar:
```bash
python polymarket_engine/run.py fetch
```

### 4. Analisis & Backtesting
Validasi strategi menggunakan data historis:
```bash
python polymarket_engine/run.py analyze
python polymarket_engine/run.py backtest
```

### 5. Menjalankan Bot Otomatis
Luncurkan bot scalper otomatis:
```bash
python polymarket_engine/run.py bot
```

### 6. Order Manual (Opsional)
Gunakan perintah `trade` untuk menempatkan satu order spesifik:
```bash
python polymarket_engine/run.py trade --token <TOKEN_ID> --price <PRICE> --size <SIZE> --side <BUY|SELL>
```

---
**Peringatan Keamanan:** Jangan pernah membagikan file `.env` Anda atau mengunggahnya ke repositori publik. Selalu pastikan Anda memahami risiko trading otomatis di pasar prediksi.
