"""Server kecil dashboard: membaca MongoDB, menyisipkan data ke halaman HTML.

Data dibaca ulang paling lama tiap 60 detik, jadi hasil stream_job yang baru
ikut muncul setelah halaman dimuat ulang.
"""
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from ekspor_data import bangun_halaman, dari_mongo

AMBIL = dari_mongo(os.environ.get("MONGO_URI", "mongodb://mongo:27017"))
SIMPAN = {"t": 0.0, "html": None}


def halaman():
    if SIMPAN["html"] is None or time.time() - SIMPAN["t"] > 60:
        SIMPAN["html"] = bangun_halaman(AMBIL).encode("utf-8")
        SIMPAN["t"] = time.time()
    return SIMPAN["html"]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] not in ("/", "/index.html"):
            self.send_error(404, "Halaman tidak ada")
            return
        try:
            isi, kode, jenis = halaman(), 200, "text/html; charset=utf-8"
        except Exception as e:
            # biasanya MongoDB belum jalan atau notebook 07 belum dijalankan
            isi, kode, jenis = f"Data belum siap: {e}".encode("utf-8"), 503, "text/plain; charset=utf-8"
        self.send_response(kode)
        self.send_header("Content-Type", jenis)
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8501))
    print(f"Dashboard jalan di http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
