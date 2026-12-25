"""Menyusun data dashboard dari koleksi MongoDB database fp.

Dipakai dua cara:
1. oleh server.py (dashboard live di Docker), lewat fungsi bangun_halaman();
2. dari terminal, untuk membuat satu file HTML statis siap deploy:
   python dashboard/ekspor_data.py --keluar docs/index.html
"""
import argparse
import json
import os
from collections import defaultdict

import pandas as pd

ARTI = {"increasing": "naik", "decreasing": "turun", "no trend": "stabil"}
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web", "index.template.html")


def _jam(v):
    # tanggal dari MongoDB berupa datetime UTC, disamakan formatnya untuk halaman
    return v.strftime("%Y-%m-%dT%H:%M:%SZ") if hasattr(v, "strftime") else str(v)


def bangun_data(ambil):
    """ambil(nama_koleksi) mengembalikan list dokumen tanpa _id"""
    b = pd.DataFrame(ambil("bulanan")).sort_values("bulan")
    topik = [c for c in b.columns if c not in ("bulan", "total")]
    th = b.assign(t=b.bulan.str[:4]).drop(columns=["bulan", "total"]).groupby("t").mean() * 100
    th0, th1 = th.index[0], th.index[-1]
    tren = {r["topik"]: r for r in ambil("uji_tren")}
    info = {r["nama_cluster"]: r for r in ambil("cluster_info")}

    topics = [dict(nama=t, a=round(th.loc[th0, t], 1), z=round(th.loc[th1, t], 1),
                   arah=ARTI[tren[t]["arah"]], slope=round(tren[t]["slope"] * 1200, 2),
                   isu=info[t]["isu"], kata=info[t]["kata_teratas"].split(", ")[:6], jumlah=int(info[t]["jumlah"]))
              for t in topik]
    topics.sort(key=lambda x: -x["z"])

    bi = pd.DataFrame(ambil("bulanan_isu")).sort_values("bulan")
    ti = bi.assign(t=bi.bulan.str[:4]).drop(columns=["bulan", "total"]).groupby("t").mean() * 100
    ui = {r["isu"]: ARTI[r["arah"]] for r in ambil("uji_tren_isu")}
    isu = sorted([dict(nama=c, a=round(ti.loc[th0, c], 1), z=round(ti.loc[th1, c], 1), arah=ui.get(c, "stabil"))
                  for c in ti.columns], key=lambda x: -x["z"])

    proj_all = {r["topik"]: dict(bulan=r["bulan"], nilai=[round(v * 100, 2) for v in r["nilai"]],
                                 b80=[[round(a * 100, 2), round(z * 100, 2)] for a, z in r["b80"]],
                                 s=round(r["mae_sarima"] * 100, 2), n=round(r["mae_naive"] * 100, 2), pakai=bool(r["dipakai"]))
                for r in ambil("proyeksi")}

    # hasil streaming: jumlah post per jam per topik
    sj = defaultdict(lambda: defaultdict(int))
    for r in ambil("stream_jam"):
        sj[_jam(r["jam"])][r["topik"]] += int(r["n"])
    stream_full = [dict(j=j, t=dict(sj[j])) for j in sorted(sj)]

    return dict(
        topics=topics, isu=isu,
        volume=[dict(b=r.bulan, n=int(r.total)) for r in b.itertuples()],
        contoh={r["topik"]: r["judul"][:4] for r in ambil("contoh")},
        tahun={t: [round(th.loc[y, t], 2) for y in th.index] for t in topik},
        tahun_idx=list(th.index),
        isu_tahun={c: [round(ti.loc[y, c], 2) for y in ti.index] for c in ti.columns},
        bulan=list(b.bulan),
        bul={t: [round(v * 100, 2) for v in b[t]] for t in topik},
        proj_all=proj_all,
        titik={r["topik"]: r["bulan"] for r in ambil("titik_ubah")},
        teks={r["topik"]: ARTI[r["arah"]] for r in ambil("uji_tren_teks")},
        kata10={r["nama_cluster"]: [w.strip() for w in r["kata_teratas"].split(",")] for r in info.values()},
        stream_full=stream_full,
    )


def bangun_halaman(ambil):
    data = json.dumps(bangun_data(ambil), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    with open(TEMPLATE, encoding="utf-8") as f:
        return f.read().replace("__DATA__", data)


def dari_mongo(uri):
    from pymongo import MongoClient
    db = MongoClient(uri, serverSelectionTimeoutMS=5000)["fp"]
    return lambda nama: list(db[nama].find({}, {"_id": 0}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Buat file HTML dashboard statis dari MongoDB")
    ap.add_argument("--mongo", default=os.environ.get("MONGO_URI", "mongodb://localhost:27017"))
    ap.add_argument("--keluar", default="docs/index.html")
    arg = ap.parse_args()
    html = bangun_halaman(dari_mongo(arg.mongo))
    os.makedirs(os.path.dirname(os.path.abspath(arg.keluar)), exist_ok=True)
    with open(arg.keluar, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Tersimpan: {arg.keluar} ({len(html) // 1024} KB)")
