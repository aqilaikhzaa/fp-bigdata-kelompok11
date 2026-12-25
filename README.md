[# Indikator Isu Pasar Kerja dari Keluhan Pencari Kerja di Reddit

Final Project Analisis Big Data. Data: 217.127 post r/recruitinghell Jan 2018 – Des 2026 (arsip Arctic Shift).
Keluhan dikelompokkan menjadi topik dengan clustering (TF-IDF + Bisecting K-Means), lalu proporsi tiap topik per bulan dianalisis (tren, titik perubahan, proyeksi) dan dipantau lewat simulasi stream.

## Struktur folder
- `common/` : aturan cleaning yang dipakai batch dan stream
- `notebooks/` : 02_cleaning, 03_clustering, 07_agregasi, 08_analisis
- `stream/` : producer.py (replay ke Kafka) dan stream_job.py (Spark Structured Streaming)
- `dashboard/` : aplikasi Streamlit 5 halaman
- `docker/spark/` : image Spark + pustaka Python yang dibutuhkan
- `reports/figures/` : grafik untuk laporan dan PPT
- `data/` dan `models/` : tidak di-push (lihat .gitignore)

## Setup di laptop baru (dari nol)

### 1. Install
- Docker Desktop (https://www.docker.com/products/docker-desktop/), lalu buka dan tunggu sampai "Engine running"
- VS Code

### 2. Siapkan folder
Ekstrak `fp-bigdata-kode.zip`, lalu buka folder `fp-bigdata` di VS Code (File → Open Folder). Folder `data\raw` dan `jars` sudah ada, masih kosong.

### 3. Taruh data
Pilih salah satu:
- **A. Punya data mentah lengkap:** salin `r_recruitinghell_posts.jsonl` ke `data\raw\`. Jalankan notebook mulai dari 02.
- **B. Tidak punya data mentah lengkap:** ekstrak `fp-bigdata-data.zip` di folder utama (hasilnya `data\interim\posts` dan `data\raw\raw_2025_2026.jsonl.gz`). Isinya hasil cleaning data asli (166.055 post, sama dengan keluaran notebook 02). Jalankan notebook mulai dari 03.

### 4. Nyalakan container
```
docker compose up -d --build
```
Pertama kali bisa 10–20 menit karena image Spark diunduh.

### 5. Buka Jupyter
```
docker compose exec spark jupyter server list
```
Ganti nama container di depan link jadi `localhost`, contoh `http://localhost:8888/?token=...`. Masuk ke folder `work/notebooks`.

### 6. Jalankan notebook berurutan (Run → Run All Cells)
`02_cleaning` (lewati kalau pilih B) → `03_clustering` → `07_agregasi` → `08_analisis`

### 7. Dashboard
Buka `http://localhost:8501`. Kalau isinya kosong, jalankan `docker compose restart dashboard`.

### 8. Stream (opsional)
Unduh 4 file jar di bagian bawah, taruh di folder `jars\`. Buka dua terminal:
```
docker compose exec spark bash -c "cd work && spark-submit --jars jars/spark-sql-kafka-0-10_2.12-3.5.3.jar,jars/spark-token-provider-kafka-0-10_2.12-3.5.3.jar,jars/kafka-clients-3.4.1.jar,jars/commons-pool2-2.11.1.jar stream/stream_job.py"
docker compose exec spark bash -c "cd work && python stream/producer.py"
```
Kalau pilih B, producer dijalankan dengan `python stream/producer.py --file data/raw/raw_2025_2026.jsonl.gz`.
Jalankan producer sekali saja per sesi stream, supaya data tidak dobel.

## Hasil utama (data penuh)
- 166.055 post bersih, 148.660 post dikelompokkan menjadi 12 topik (post < 5 kata bermakna tidak dikelompokkan).
- Topik "Lama mencari kerja" naik dari 12,5% (2018) menjadi 21,0% (2026), titik perubahan Juni 2023.
- Keluhan tentang tahap akhir rekrutmen (final round, hiring manager, background check) naik; keluhan tentang recruiter dan telepon turun.
- Isu: 5 isu berita + 1 isu dari data (seleksi tahap akhir: final round, interview, background check), sisanya `lainnya`.
- PHK tidak muncul sebagai topik sendiri; post yang menyebut layoff paling banyak ada di topik "Lama mencari kerja".

## File jar konektor Kafka (folder `jars/`)
- https://repo1.maven.org/maven2/org/apache/spark/spark-sql-kafka-0-10_2.12/3.5.3/spark-sql-kafka-0-10_2.12-3.5.3.jar
- https://repo1.maven.org/maven2/org/apache/spark/spark-token-provider-kafka-0-10_2.12/3.5.3/spark-token-provider-kafka-0-10_2.12-3.5.3.jar
- https://repo1.maven.org/maven2/org/apache/kafka/kafka-clients/3.4.1/kafka-clients-3.4.1.jar
- https://repo1.maven.org/maven2/org/apache/commons/commons-pool2/2.11.1/commons-pool2-2.11.1.jar
](https://github.com/aqilaikhzaa/fp-bigdata-kelompok11)
