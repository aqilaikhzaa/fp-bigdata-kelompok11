# Papan Keluhan: Indikator Isu Pasar Kerja dari Keluhan Pencari Kerja di Reddit

Final Project mata kuliah Analisis Big Data. Prodi Sains Data, Departemen Statistika, Fakultas Sains dan Analitika Data, Institut Teknologi Sepuluh Nopember, 2026.

Dashboard: https://jazzy-sable-3ef12b.netlify.app

## Kelompok 11

| Nama | NRP |
|---|---|
| Violita Karina Putri | 5052241009 |
| Azizah Adilah | 5052241027 |
| Aqila Ikhza Kusumawardani | 5052241032 |

Dosen pengampu: Dr. Muhammad Ahsan, S.Si.

## Deskripsi proyek

Proyek ini melihat isu apa yang benar-benar berubah dalam keluhan pencari kerja, berdasarkan post di subreddit r/recruitinghell selama Januari 2018 sampai Desember 2026. Isu yang ramai di berita, seperti AI screening dan lowongan palsu, belum tentu sama dengan yang paling dirasakan pencari kerja. Keluhan dikelompokkan menjadi topik dengan clustering, lalu porsi tiap topik per bulan dianalisis trennya, dicari titik perubahannya, dan diproyeksikan enam bulan ke depan. Hasilnya disajikan dalam dashboard dan dilengkapi simulasi pemantauan dengan data stream.

Tahapan proyek:

1. Pengambilan 217.127 post r/recruitinghell dari arsip Arctic Shift (file JSONL 793 MB).
2. Data cleaning dengan Apache Spark hingga diperoleh 166.055 post.
3. Representasi teks dengan TF-IDF (3.000 kata) dan clustering dengan Bisecting K-Means menjadi 12 topik (148.660 post).
4. Agregasi proporsi topik per bulan dengan pola MapReduce di Spark.
5. Analisis tren (Mann-Kendall), titik perubahan (PELT), dan proyeksi 6 bulan (SARIMA dibandingkan dengan metode naive).
6. Simulasi stream dengan Kafka dan Spark Structured Streaming, termasuk deteksi lonjakan per jam.
7. Penyimpanan hasil di MongoDB dan penyajian dalam dashboard.

Hasil utama:

- Keluhan dampak mental (topik "Lama mencari kerja") naik dari 12,5% (2018) menjadi 21,0% (2026), dengan titik perubahan Juni 2023.
- Keluhan seleksi tahap akhir (final round, interview, background check) naik dari 4,5% menjadi 15,9%.
- Isu yang ramai di berita tetap kecil: AI screening 3,3% → 4,7% (tidak signifikan) dan ghost job 3,8% → 3,0% (turun).
- Masalah bergeser ke ujung proses rekrutmen: keluhan saat dihubungi recruiter turun, keluhan di tahap keputusan naik.
- SARIMA lebih akurat daripada metode naive pada 7 dari 12 topik, sehingga proyeksi hanya dipakai pada topik tersebut.

## Dataset

| Keterangan | Nilai |
|---|---|
| Sumber | Reddit, subreddit r/recruitinghell, melalui arsip Arctic Shift |
| Format | JSONL, ±793 MB |
| Rentang waktu post | Januari 2018 sampai 3 Desember 2026 |
| Jumlah data mentah | 217.127 post |
| Jumlah data bersih | 166.055 post |
| Jumlah data dikelompokkan | 148.660 post (12 topik) |
| Bahasa | Inggris |

Data mentah tidak diunggah ke repository ini karena melebihi batas ukuran file GitHub.

### Atribut yang digunakan

| Atribut | Keterangan |
|---|---|
| `id` | ID unik post |
| `created_utc` | Waktu post dibuat |
| `title`, `selftext` | Judul dan isi post (fitur utama) |
| `is_self` | Post berupa teks atau tautan/gambar |
| `num_comments`, `score` | Jumlah komentar dan skor post |
| `link_flair_text` | Label flair post |
| `over_18` | Penanda konten NSFW |
| `removed_by_category`, `distinguished`, `stickied`, `pinned`, `crosspost_parent` | Penanda post dihapus, post moderator, dan crosspost (dipakai untuk penyaringan) |

### Data cleaning

| Tahap | Jumlah data | Terbuang |
|---|---|---|
| Data mentah | 217.127 | 0 |
| Post yang sudah dihapus (penulis, moderator, atau Reddit) | 177.737 | 39.390 |
| Post pengumuman moderator | 177.717 | 20 |
| Crosspost | 169.582 | 8.135 |
| Flair Karma-bot dan Repost | 169.428 | 154 |
| Teks kurang dari 3 kata setelah dibersihkan | 167.284 | 2.144 |
| Teks kembar (minimal 8 kata) | 166.055 | 1.229 |

Selain penyaringan di atas, teks dirapikan: entitas HTML didekode, Unicode diseragamkan (NFKC), serta URL, markdown, dan simbol dihapus. Sebanyak 17.395 post yang memiliki kurang dari 5 kata bermakna setelah stopword dibuang tidak diikutkan dalam clustering.

### Topik keluhan

| Topik | Jumlah post | 2018 | 2026 |
|---|---|---|---|
| Keluhan umum proses rekrutmen | 52.967 | 48,7% | 33,2% |
| Lama mencari kerja | 27.229 | 12,5% | 21,0% |
| Hiring manager dan keputusan akhir | 9.950 | 3,8% | 7,3% |
| Final round dan tawaran kerja | 8.533 | 1,1% | 7,2% |
| Email follow-up dan penolakan | 8.471 | 3,1% | 5,7% |
| Telepon dan jadwal dengan recruiter | 8.435 | 9,2% | 4,9% |
| Pengalaman saat interview | 7.743 | 3,1% | 5,1% |
| Formulir lamaran, tes, dan ATS | 7.742 | 3,3% | 4,7% |
| Perilaku recruiter | 5.753 | 9,4% | 2,8% |
| LinkedIn, lowongan, dan scam | 4.932 | 3,8% | 3,0% |
| Background check | 4.528 | 0,2% | 3,6% |
| Syarat pengalaman entry level | 2.377 | 1,7% | 1,5% |

Nama topik diberikan berdasarkan 10 kata teratas setiap cluster. Nilai k = 12 dipilih karena hasilnya stabil antar-seed (ARI ≥ 0,95), topik terbesar tidak lebih dari 40%, dan silhouette-nya tertinggi di antara nilai k yang memenuhi dua syarat tersebut.

## Menjalankan proyek secara lokal

Kebutuhan: Docker Desktop dan VS Code.

1. Clone repository ini, lalu buka foldernya di VS Code.
2. Siapkan data dan file pendukung yang tidak ikut diunggah:
   - Data mentah: salin `r_recruitinghell_posts.jsonl` ke `data/raw/`.
   - File jar konektor Kafka: unduh keempat file di bagian [File jar konektor Kafka](#file-jar-konektor-kafka), lalu simpan di folder `jars/`.
3. Nyalakan semua container:
   ```
   docker compose up -d --build
   ```
   Proses pertama kali bisa memakan waktu 10–20 menit.
4. Buka Jupyter:
   ```
   docker compose exec spark jupyter server list
   ```
   Ganti nama container pada link menjadi `localhost`, misalnya `http://localhost:8888/?token=...`, lalu buka folder `work/notebooks`.
5. Jalankan notebook secara berurutan: `02_cleaning` → `03_clustering` → `07_agregasi` → `08_analisis`.
6. Buka dashboard di `http://localhost:8501`. Jika masih kosong, jalankan `docker compose restart dashboard`.
7. (Opsional) Jalankan stream di dua terminal terpisah:
   ```
   docker compose exec spark bash -c "cd work && spark-submit --jars jars/spark-sql-kafka-0-10_2.12-3.5.3.jar,jars/spark-token-provider-kafka-0-10_2.12-3.5.3.jar,jars/kafka-clients-3.4.1.jar,jars/commons-pool2-2.11.1.jar stream/stream_job.py"
   docker compose exec spark bash -c "cd work && python stream/producer.py"
   ```
   Jalankan producer sekali saja per sesi agar data tidak tercatat dua kali.

Untuk laptop dengan RAM 8 GB, matikan aplikasi lain sebelum menjalankan notebook. Jika Spark kehabisan memori, kecilkan `spark.driver.memory` pada notebook menjadi `2g`.

## Panduan penggunaan dashboard

Dashboard terdiri atas empat halaman yang dapat dipilih melalui menu di bagian atas. Tombol Replay di kanan atas menunjukkan jam simulasi stream yang sedang diputar.

### 1. Apa yang berubah
<p align="center">
  <img width="700" alt="Halaman Apa yang berubah" src="https://github.com/user-attachments/assets/a8bb0ccc-0de8-4e7d-a2c4-c17f67f0f0b5" />
  <br><sub>Tampilan halaman Apa yang berubah</sub>
</p>

Halaman ini membandingkan isu yang ramai di berita dengan keluhan yang sebenarnya.

- Pilih tahun pembanding (2019–2026) untuk dibandingkan dengan 2018.
- Pilih isu (dampak mental, ghosting/rejection, seleksi tahap akhir, AI screening, ghost job) untuk melihat grafik tren bulanannya.
- Grafik Isu besar menampilkan porsi tiap isu pada 2018 dan tahun pembanding.
- Grafik Apakah keluhannya makin banyak? menampilkan jumlah post per tahun. Karena jumlah post terus bertambah, grafik lain memakai porsi (%), bukan jumlah.

### 2. Di tahap mana
<p align="center">
  <img width="700" alt="Halaman Di tahap mana" src="https://github.com/user-attachments/assets/220d6571-f259-4640-88b2-a37dfe54c80d" />
  <br><sub>Tampilan halaman Di tahap mana</sub>
</p>

Halaman ini menunjukkan tahap rekrutmen yang paling banyak dikeluhkan.

- Grafik Keluhan per tahap membandingkan 2018 (abu-abu) dengan tahun pembanding (ungu) untuk tahap Melamar, Dihubungi, Interview, Keputusan, dan Masih mencari.
- Heatmap Topik dari tahun ke tahun: makin terang kotaknya, makin sering topik itu dikeluhkan.
- Klik salah satu dari 12 topik untuk melihat detailnya: tren bulanan, titik perubahan, kata yang sering muncul, dan contoh judul post.

### 3. Ke depan
<p align="center">
  <img width="700" alt="Halaman Ke depan" src="https://github.com/user-attachments/assets/f7fa0954-fed9-44a9-9200-ca8d5c27c5aa" />
  <br><sub>Tampilan halaman Ke depan</sub>
</p>

Halaman ini menampilkan perkiraan enam bulan ke depan.

- Pilih topik untuk melihat grafik data asli, perkiraan, dan rentang kemungkinannya.
- Panel Tingkat Akurasi Prediksi membandingkan rata-rata meleset model SARIMA dengan tebakan sederhana (naive). Label "model" berarti SARIMA lebih akurat, sedangkan "sederhana" berarti proyeksi tetap memakai tebakan sederhana.
- Bagian Seberapa yakin arah trennya? membandingkan arah tren semua post dengan arah tren post yang berisi teks saja.

### 4. Pemantauan
<p align="center">
  <img width="700" alt="Halaman Pemantauan" src="https://github.com/user-attachments/assets/0e4147a9-705a-4bde-b061-7324ca2b335d" />
  <br><sub>Tampilan halaman Pemantauan</sub>
</p>

Halaman ini menyimulasikan pemantauan keluhan dengan memutar ulang data 1 Januari 2025 sampai 3 Desember 2026 jam per jam.

- Gunakan tombol Jeda, 1x, 3x, 10x, dan Ulangi untuk mengatur pemutaran.
- Grafik Post per jam menampilkan tiga hari terakhir. Batang kuning menandai lonjakan, yaitu jam dengan jumlah post melebihi rata-rata + 2 SD dari 24 jam sebelumnya dan minimal 8 post.
- Panel Paling ramai 24 jam terakhir dan Lonjakan terbaru dapat diklik untuk melompat ke jam tersebut.

Ini adalah replay data historis, bukan pemantauan Reddit secara langsung.

## Struktur folder

```
common/                    aturan cleaning yang dipakai batch dan stream
notebooks/                 02_cleaning, 03_clustering, 07_agregasi, 08_analisis
stream/                    producer.py (replay ke Kafka), stream_job.py (Spark Structured Streaming)
dashboard/                 server dashboard, ekspor data, dan template halaman web
docs/index.html            dashboard statis yang dipublikasikan di Netlify
docker/spark/              image Spark beserta pustaka Python
reports/figures/           grafik untuk laporan dan presentasi
docker-compose.yml         konfigurasi container Spark, Kafka, MongoDB, dan dashboard
```

Folder `data/`, `models/`, `chk/`, dan `jars/` tidak diunggah (lihat `.gitignore`). Isi `models/` dan `chk/` dibuat ulang saat notebook dan stream dijalankan.

## File jar konektor Kafka

Simpan keempat file berikut di folder `jars/`:

- https://repo1.maven.org/maven2/org/apache/spark/spark-sql-kafka-0-10_2.12/3.5.3/spark-sql-kafka-0-10_2.12-3.5.3.jar
- https://repo1.maven.org/maven2/org/apache/spark/spark-token-provider-kafka-0-10_2.12/3.5.3/spark-token-provider-kafka-0-10_2.12-3.5.3.jar
- https://repo1.maven.org/maven2/org/apache/kafka/kafka-clients/3.4.1/kafka-clients-3.4.1.jar
- https://repo1.maven.org/maven2/org/apache/commons/commons-pool2/2.11.1/commons-pool2-2.11.1.jar

## Keterbatasan

- Data berasal dari forum berbahasa Inggris, sehingga tidak menggambarkan seluruh pencari kerja dan tidak dapat langsung digeneralisasi ke Indonesia.
- Forum keluhan wajar bernada negatif.
- Isi post berupa gambar atau tautan tidak dianalisis (tanpa OCR).
- Nama topik diberikan berdasarkan interpretasi kata teratas setiap cluster.
- Angka yang ditampilkan adalah porsi keluhan, bukan tingkat pengangguran.

Proyek ini dibuat untuk keperluan tugas kuliah dan tidak berafiliasi dengan Reddit maupun Arctic Shift.
