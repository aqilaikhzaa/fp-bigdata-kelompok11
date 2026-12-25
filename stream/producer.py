"""Replay post 2025-2026 dari data mentah ke Kafka (topik reddit_raw).

Dijalankan dari folder utama repo:
    python stream/producer.py                # 1 hari = 1 detik
    python stream/producer.py --cepat 0.2    # 1 hari = 0,2 detik
"""
import argparse, gzip, json, os, time
from kafka import KafkaProducer

KOLOM = ["id", "created_utc", "title", "selftext", "is_self", "num_comments", "score",
         "over_18", "link_flair_text", "removed_by_category", "distinguished",
         "stickied", "pinned", "crosspost_parent"]
MULAI = 1735689600   # 1 Jan 2025 UTC

ap = argparse.ArgumentParser()
ap.add_argument("--file", default="data/raw/r_recruitinghell_posts.jsonl")
ap.add_argument("--server", default=os.environ.get("KAFKA_SERVER", "kafka:9092"))
ap.add_argument("--cepat", type=float, default=1.0, help="detik per 1 hari data")
args = ap.parse_args()

# data mentah dibaca baris per baris; hanya post 2025-2026 dan 14 kolom yang diambil
buka = gzip.open if args.file.endswith(".gz") else open
posts = []
with buka(args.file, "rt", encoding="utf-8") as f:
    for baris in f:
        d = json.loads(baris)
        t = int(float(d.get("created_utc") or 0))
        if t >= MULAI:
            pesan = {k: d.get(k) for k in KOLOM}
            pesan["created_utc"] = t
            posts.append(pesan)
posts.sort(key=lambda p: p["created_utc"])
print(f"{len(posts)} post akan dikirim, perkiraan {len(posts) and (posts[-1]['created_utc'] - posts[0]['created_utc']) / 86400 * args.cepat / 60:.1f} menit")

prod = KafkaProducer(bootstrap_servers=args.server,
                     value_serializer=lambda v: json.dumps(v).encode("utf-8"))
sebelum = None
for i, p in enumerate(posts, 1):
    if sebelum is not None:
        time.sleep((p["created_utc"] - sebelum) / 86400 * args.cepat)
    prod.send("reddit_raw", p)
    sebelum = p["created_utc"]
    if i % 5000 == 0:
        print(i, "terkirim", time.strftime("%Y-%m-%d", time.gmtime(sebelum)), flush=True)
prod.flush()
print("Selesai.")
