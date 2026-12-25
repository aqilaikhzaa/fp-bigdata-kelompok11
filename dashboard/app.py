import os
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from pymongo import MongoClient

st.set_page_config(page_title="Papan Keluhan Kerja", layout="wide", initial_sidebar_state="collapsed")

# ------------------------------------------------------------------ warna dan gaya
BG, PANEL, FLAP, TEKS, REDUP, GARIS, KUNING, HIJAU = (
    "#2B2F33", "#1F2225", "#34383C", "#EDEAE2", "#A7ABA9", "#3B4045", "#F4B400", "#7FB59A")
DATA, DATA_REDUP = "#8FB8DE", "#4A5560"   # warna data; kuning hanya untuk sorotan

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&display=swap');
html, body, [class*="css"], .stMarkdown, .stTabs, button, input, select {{font-family:'Archivo',sans-serif!important}}
#MainMenu, header[data-testid="stHeader"], footer, [data-testid="stToolbar"], [data-testid="collapsedControl"] {{display:none!important}}
.stApp {{background:{BG}}}
.block-container {{max-width:1240px;padding:1.2rem 2.2rem 3rem}}
.logo {{font-stretch:75%;font-weight:800;font-size:24px;letter-spacing:.01em;text-transform:uppercase;color:{TEKS};margin:6px 0 2px}}
.stTabs [data-baseweb="tab-list"] {{gap:28px;border-bottom:1px solid {GARIS}}}
.stTabs [data-baseweb="tab"] {{height:46px;padding:0;background:none;color:{REDUP};font-stretch:92%;font-size:15px}}
.stTabs [aria-selected="true"] {{color:{KUNING}!important}}
.stTabs [data-baseweb="tab-highlight"] {{background:{KUNING}}}
.stTabs [data-baseweb="tab-border"] {{display:none}}
h1.judul {{font-stretch:75%;font-weight:700;font-size:46px;line-height:1;text-transform:uppercase;color:{TEKS};margin:28px 0 12px;max-width:860px}}
p.lead {{font-size:16.5px;line-height:1.6;color:{REDUP};max-width:780px;margin:0 0 26px}}
p.lead b {{color:{TEKS};font-weight:600}}
.panel {{background:{PANEL};border:1px solid {GARIS};border-radius:4px;padding:22px 24px;margin-bottom:22px}}
.panel h3 {{font-stretch:85%;text-transform:uppercase;letter-spacing:.02em;font-size:15px;font-weight:700;color:{TEKS};margin:0 0 4px;padding:0}}
.panel .ket {{font-size:13.5px;color:{REDUP};margin:0 0 16px;line-height:1.5}}
.insight {{border-left:3px solid {KUNING};padding:4px 0 4px 14px;color:{TEKS};font-size:15px;line-height:1.55;margin:0 0 18px}}
[data-testid="stVerticalBlockBorderWrapper"] {{background:{PANEL};border-color:{GARIS}!important;border-radius:4px}}
.flap i {{display:inline-block;width:25px;height:38px;margin-right:2px;background:linear-gradient({FLAP} 50%,#2C3034 50%);border-radius:2px;text-align:center;font-style:normal;font-weight:700;font-size:24px;line-height:38px;color:#F2EFE7;font-stretch:80%;box-shadow:inset 0 -1px 0 #1A1C1E}}
.stat {{display:flex;gap:40px;flex-wrap:wrap;margin:0 0 26px}} .stat span.l {{display:block;font-size:13px;color:{REDUP};margin-top:6px}}
table.t {{width:100%;border-collapse:collapse;color:{TEKS}}}
table.t th {{text-align:left;font-size:12.5px;font-weight:500;color:{REDUP};padding:8px 10px;border-bottom:1px solid {GARIS}}}
table.t td {{padding:10px 10px;font-size:15px;border-bottom:1px solid #2A2E32}} table.t tr:last-child td {{border-bottom:0}}
table.t .r {{text-align:right}} table.t .m {{color:{REDUP}}}
.st {{font-weight:800;letter-spacing:.06em;font-stretch:80%;text-transform:uppercase;font-size:13px}}
.naik {{color:{KUNING}}} .turun {{color:{HIJAU}}} .stabil {{color:{REDUP}}}
.pipa {{display:grid;grid-template-columns:repeat(5,1fr)}} .tahap {{padding:0 16px;border-left:1px solid {GARIS}}} .tahap:first-child {{border-left:0;padding-left:0}}
.tahap h4 {{font-stretch:85%;text-transform:uppercase;letter-spacing:.03em;font-size:13px;color:{REDUP};margin:0 0 8px;font-weight:700}}
.row {{padding:11px 0;border-top:1px solid #2A2E32;display:grid;grid-template-columns:1fr auto;gap:6px 8px;color:{TEKS}}}
.row .nm {{grid-column:1/3;font-size:14px;line-height:1.3}}
.row .bar {{grid-column:1/3;position:relative;height:13px}} .row .bar i {{position:absolute;left:0;height:5px;border-radius:2px}}
.row .b1 {{top:0;background:{DATA_REDUP}}} .row .b2 {{top:7px;background:{DATA}}}
.row .val {{font-size:13px;color:{REDUP}}} .row .val b {{color:{TEKS};margin-left:4px}}
.leg {{display:flex;gap:20px;font-size:12.5px;color:{REDUP};margin-bottom:12px}} .leg i {{display:inline-block;width:14px;height:5px;border-radius:2px;margin-right:6px;vertical-align:middle}}
.kata span {{display:inline-block;margin:0 6px 8px 0;padding:4px 10px;border:1px solid {GARIS};border-radius:3px;font-size:14px;color:{TEKS}}}
ul.contoh, ul.daftar {{padding:0!important;margin:0!important}} ul.contoh li, ul.daftar li {{margin:0!important}} ul.contoh li {{list-style:none;padding:12px 0;border-top:1px solid #2A2E32;font-size:15px;line-height:1.45;color:{TEKS}}} ul.contoh li:first-child {{border-top:0;padding-top:0}}
ul.daftar li {{list-style:none;display:flex;justify-content:space-between;gap:10px;padding:8px 10px;border-radius:3px;font-size:14px;color:{TEKS}}}
ul.daftar li span {{color:{REDUP}}} ul.daftar li.on {{background:{FLAP};font-weight:600}}
[data-testid="stPlotlyChart"] {{background:{PANEL};border:1px solid {GARIS};border-top:0;border-radius:0 0 4px 4px;padding:0 14px 12px;margin-bottom:22px}}
.kpi {{display:flex;gap:40px;margin:0 0 22px;flex-wrap:wrap}} .kpi div {{font-size:13px;color:{REDUP}}} .kpi b {{display:block;font-size:22px;color:{TEKS};font-weight:700;margin-top:2px;font-stretch:85%}}
.stSelectbox label, .stRadio label {{color:{REDUP}!important}}
</style>""", unsafe_allow_html=True)


# ------------------------------------------------------------------ data
@st.cache_resource
def koneksi():
    return MongoClient(os.environ.get("MONGO_URI", "mongodb://mongo:27017"))["fp"]


db = koneksi()


@st.cache_data(ttl=600)
def ambil(nama):
    return pd.DataFrame(list(db[nama].find({}, {"_id": 0})))


def k(x, d=1):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def ribu(n):
    return f"{int(n):,}".replace(",", ".")


BULAN_ID = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def bln(x, pendek=False):
    p = pd.Period(x, "M")
    nama = BULAN_ID[p.month - 1]
    return f"{nama[:3] if pendek else nama} {p.year}"


def flap(teks):
    return '<span class="flap">' + "".join(f"<i>{c}</i>" for c in str(teks)) + "</span>"


def status(arah):
    s = {"increasing": "naik", "decreasing": "turun", "no trend": "stabil"}.get(arah, arah)
    return f'<span class="st {s}">{s}</span>'


def panel(judul, ket, isi):
    return f'<div class="panel"><h3>{judul}</h3><p class="ket">{ket}</p>{isi}</div>'


def gaya(fig, h=300):
    fig.update_traces(selector=dict(type="scatter"), mode="lines")
    fig.update_layout(height=h, margin=dict(l=8, r=8, t=8, b=8), paper_bgcolor=PANEL, plot_bgcolor=PANEL,
                      font=dict(family="Archivo", color=REDUP, size=12), showlegend=False, hovermode="x unified")
    fig.update_xaxes(showgrid=False, linecolor=GARIS, tickfont=dict(color=REDUP), tickformat="%Y")
    fig.update_yaxes(gridcolor="#2E3236", zeroline=False, tickfont=dict(color=REDUP))
    return fig


def tampil(fig):
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


TAHAP = [
    ("Melamar", ["Formulir lamaran, tes, dan ATS", "LinkedIn, lowongan, dan scam", "Syarat pengalaman entry level"]),
    ("Dihubungi recruiter", ["Telepon dan jadwal dengan recruiter", "Perilaku recruiter"]),
    ("Interview", ["Pengalaman saat interview", "Hiring manager dan keputusan akhir"]),
    ("Keputusan", ["Final round dan tawaran kerja", "Background check", "Email follow-up dan penolakan"]),
    ("Masih mencari", ["Lama mencari kerja"]),
]
# deskripsi ditulis kelompok setelah membaca kata teratas dan contoh post tiap cluster
DESKRIPSI = {
    "Keluhan umum proses rekrutmen": "Keluhan campuran tentang proses melamar: gaji, posisi, recruiter, dan lamaran yang ditolak. Cluster paling besar dan paling umum.",
    "Lama mencari kerja": "Cerita sudah berbulan-bulan sampai bertahun-tahun melamar tanpa hasil, sering disertai syarat pengalaman dan rasa putus asa, termasuk setelah terkena PHK.",
    "Final round dan tawaran kerja": "Proses yang berlarut di tahap akhir: final round berkali-kali, tawaran lisan yang tidak kunjung tertulis, atau tawaran yang dibatalkan.",
    "Hiring manager dan keputusan akhir": "Interview dengan hiring manager lalu menunggu keputusan. Banyak cerita ditolak atau tidak dikabari setelah tahap ini.",
    "Email follow-up dan penolakan": "Menunggu balasan, mengirim email follow-up, dan menerima email penolakan, sering tanpa alasan.",
    "Pengalaman saat interview": "Pengalaman di dalam interview: pertanyaan yang tidak relevan, interviewer yang tidak siap, atau tugas panjang tanpa bayaran.",
    "Telepon dan jadwal dengan recruiter": "Telepon pertama dengan recruiter: jadwal dibatalkan, recruiter tidak muncul, atau panggilan yang ternyata penipuan.",
    "Background check": "Masalah setelah menerima tawaran: background check (HireRight, Sterling), verifikasi riwayat kerja, dan tanggal mulai yang tertunda.",
    "Formulir lamaran, tes, dan ATS": "Formulir lamaran yang panjang (misalnya Workday), tes kepribadian dan asesmen online, serta cover letter.",
    "LinkedIn, lowongan, dan scam": "Lowongan di LinkedIn dan Indeed yang mencurigakan, recruiter palsu, dan lowongan yang tampaknya tidak benar-benar dibuka.",
    "Perilaku recruiter": "Recruiter yang tidak membaca CV, menawarkan gaji rendah, atau menghubungi untuk posisi yang tidak cocok.",
    "Syarat pengalaman entry level": "Posisi entry level yang meminta pengalaman bertahun-tahun atau gelar tertentu.",
}

bulanan = ambil("bulanan")
st.markdown('<div class="logo">Papan Keluhan Kerja</div>', unsafe_allow_html=True)
tabs = st.tabs(["Ringkasan", "Topik", "Tren", "Proyeksi", "Monitor stream"])

if bulanan.empty:
    for t in tabs[:4]:
        t.warning("Data batch belum ada di MongoDB. Jalankan notebook 07 dan 08, lalu muat ulang halaman ini.")
    b = pd.DataFrame()
else:
    b = bulanan.sort_values("bulan").set_index("bulan")
    TOPIK = [c for c in b.columns if c != "total"]
    tahunan = (b[TOPIK].groupby(b.index.str[:4]).mean() * 100)
    tren = ambil("uji_tren").set_index("topik")
    titik = ambil("titik_ubah").set_index("topik")["bulan"].to_dict()
    info = ambil("cluster_info").set_index("nama_cluster")
    akhir = b.index[-1]
    th0, th1 = tahunan.index[0], tahunan.index[-1]
    urut = b.loc[akhir, TOPIK].sort_values(ascending=False).index.tolist()

    # -------------------------------------------------------------- Ringkasan
    with tabs[0]:
        lm = "Lama mencari kerja"
        naik = (tahunan.loc[th1] - tahunan.loc[th0]).sort_values(ascending=False)
        st.markdown('<h1 class="judul">Keluhan bergeser ke tahap akhir rekrutmen</h1>', unsafe_allow_html=True)
        st.markdown(f"""<div class="stat"><div>{flap(ribu(b['total'].sum()))}<span class="l">post, {th0}–{th1}</span></div>
<div>{flap(len(TOPIK))}<span class="l">topik keluhan</span></div><div>{flap(k(tahunan.loc[th1, lm]) + '%')}<span class="l">lama mencari kerja, {th1}</span></div></div>""", unsafe_allow_html=True)

        def baris(t):
            a, z = tahunan.loc[th0, t], tahunan.loc[th1, t]
            return f"""<div class="row"><span class="nm">{t}</span><span class="bar"><i class="b1" style="width:{a/22*100:.0f}%"></i><i class="b2" style="width:{z/22*100:.0f}%"></i></span>
<span class="val">{k(a)}% <b>{k(z)}%</b></span>{status(tren.loc[t, 'arah'])}</div>"""
        pipa = "".join(f'<div class="tahap"><h4>{n}</h4>{"".join(baris(t) for t in tps if t in TOPIK)}</div>' for n, tps in TAHAP)
        st.markdown(panel("Porsi topik per tahap melamar", "",
                          f'<div class="leg"><span><i style="background:{DATA_REDUP}"></i>{th0}</span><span><i style="background:{DATA}"></i>{th1}</span></div><div class="pipa">{pipa}</div>'),
                    unsafe_allow_html=True)

        kiri, kanan = st.columns([1.1, 1], gap="medium")
        with kiri:
            st.markdown(f'<div class="panel" style="margin-bottom:0;border-bottom:0;border-radius:4px 4px 0 0"><h3>Post per bulan</h3></div>', unsafe_allow_html=True)
            fig = go.Figure(go.Bar(x=pd.to_datetime(b.index), y=b["total"], marker_color=DATA, hovertemplate="%{y} post<extra></extra>"))
            tampil(gaya(fig, 250))
        with kanan:
            isu = ambil("bulanan_isu")
            ui = ambil("uji_tren_isu").set_index("isu") if "uji_tren_isu" in db.list_collection_names() else pd.DataFrame()
            if not isu.empty:
                ti = isu.assign(t=isu["bulan"].str[:4]).drop(columns=["bulan", "total"]).groupby("t").mean() * 100
                ISU = [i for i in ["dampak mental", "ghosting/rejection", "seleksi tahap akhir", "AI screening", "ghost job"] if i in ti.columns]
                arti = {"increasing": "naik", "decreasing": "turun", "no trend": "stabil"}
                lab = [f"{i} ({arti.get(ui.loc[i, 'arah'], '')})" if i in ui.index else i for i in ISU]
                fig = go.Figure()
                for th, w in [(th0, DATA_REDUP), (th1, DATA)]:
                    fig.add_trace(go.Bar(y=lab, x=ti.loc[th, ISU], orientation="h", name=th, marker_color=w,
                                         text=[k(v) + "%" for v in ti.loc[th, ISU]], textposition="outside", textfont=dict(color=TEKS),
                                         hovertemplate="%{y}, " + th + ": %{x:.1f}%<extra></extra>"))
                gaya(fig, 250).update_layout(barmode="group", bargap=.3, showlegend=True, legend=dict(orientation="h", y=1.12, x=0, font=dict(color=REDUP)), hovermode="closest")
                fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
                fig.update_xaxes(tickformat="", visible=False, range=[0, ti.loc[[th0, th1], ISU].values.max() * 1.25])
                st.markdown('<div class="panel" style="margin-bottom:0;border-bottom:0;border-radius:4px 4px 0 0"><h3>Porsi per isu (%)</h3><p class="ket" style="margin-bottom:0">Seleksi tahap akhir = isu dari data. PHK tidak terbentuk sebagai topik sendiri.</p></div>', unsafe_allow_html=True)
                tampil(fig)

    # -------------------------------------------------------------- Topik
    with tabs[1]:
        _, kol = st.columns([2.2, 1])
        pilih = kol.selectbox("Pilih topik", urut, index=urut.index("Lama mencari kerja") if "Lama mencari kerja" in urut else 0, key="topik")
        st.markdown(f'<h1 class="judul" style="margin-top:0">{pilih}</h1><p class="lead" style="margin-bottom:20px">{DESKRIPSI.get(pilih, "")}</p>', unsafe_allow_html=True)
        a, m, z = st.columns([0.8, 1.3, 1.3], gap="medium")
        with a:
            daftar = "".join(f'<li class="{"on" if t == pilih else ""}">{t}<span>{k(b.loc[akhir, t] * 100)}%</span></li>' for t in urut)
            st.markdown(panel("Semua topik", "", f'<ul class="daftar">{daftar}</ul>'), unsafe_allow_html=True)
        with m:
            kata = "".join(f"<span>{w}</span>" for w in info.loc[pilih, "kata_teratas"].split(", "))
            st.markdown(f"""<div class="stat" style="gap:28px;margin-bottom:20px"><div>{flap(ribu(info.loc[pilih, 'jumlah']))}<span class="l">post</span></div>
<div>{flap(k(b.loc[akhir, pilih] * 100) + '%')}<span class="l">porsi {bln(akhir, True)}</span></div></div>
<div class="kpi"><div>Isu<b>{info.loc[pilih, "isu"]}</b></div><div>Tren<b>{status(tren.loc[pilih, "arah"])}</b></div></div>""", unsafe_allow_html=True)
            st.markdown(panel("Kata khas", "", f'<div class="kata">{kata}</div>'), unsafe_allow_html=True)
            tb = titik.get(pilih, [])
            st.markdown(f'<div class="panel" style="margin-bottom:0;border-bottom:0;border-radius:4px 4px 0 0"><h3>Porsi per bulan (%)</h3></div>', unsafe_allow_html=True)
            fig = go.Figure(go.Scatter(x=pd.to_datetime(b.index), y=b[pilih] * 100, line=dict(color=DATA, width=1.8), hovertemplate="%{y:.1f}%<extra></extra>"))
            for x in tb:
                fig.add_vline(x=pd.to_datetime(x), line_dash="dash", line_color=KUNING, line_width=1.2)
            tampil(gaya(fig, 200))
        with z:
            contoh = ambil("contoh")
            judul = contoh.set_index("topik").loc[pilih, "judul"] if not contoh.empty and pilih in set(contoh["topik"]) else []
            isi = "".join(f"<li>{j}</li>" for j in judul[:6]) or '<li class="m">Contoh belum ada. Jalankan sel contoh di notebook 07.</li>'
            st.markdown(panel("Contoh judul post", "", f'<ul class="contoh">{isi}</ul>'), unsafe_allow_html=True)

    # -------------------------------------------------------------- Tren
    with tabs[2]:
        st.markdown('<h1 class="judul">Tren 2018–2026</h1>', unsafe_allow_html=True)
        c1, c2 = st.columns([1, 1.4])
        versi = c1.radio("Data", ["Semua post", "Post teks saja"], horizontal=True, key="versi")
        pilih = c2.selectbox("Topik", urut, index=urut.index("Lama mencari kerja") if "Lama mencari kerja" in urut else 0, key="tren_topik")
        src = b if versi == "Semua post" else ambil("bulanan_teks").sort_values("bulan").set_index("bulan")
        s = src[pilih] * 100
        tb = titik.get(pilih, [])
        p = tren.loc[pilih, "p"]
        sejak = bln(tb[-1]) if tb else "-"
        kpi = f'<div class="kpi"><div>Tren<b>{status(tren.loc[pilih, "arah"])}</b></div><div>Per tahun<b>{"+" if tren.loc[pilih, "slope"] > 0 else ""}{k(tren.loc[pilih, "slope"] * 1200, 1)} poin</b></div><div>Berubah sejak<b>{sejak}</b></div>'
        if tb:
            kpi += f'<div>Rata-rata sebelum / sesudah<b>{k(s[s.index < tb[-1]].mean())}% / {k(s[s.index >= tb[-1]].mean())}%</b></div>'
        kpi += "</div>"
        st.markdown(kpi, unsafe_allow_html=True)
        fig = go.Figure(go.Scatter(x=pd.to_datetime(s.index), y=s, line=dict(color=DATA, width=2), fill="tozeroy", fillcolor="rgba(143,184,222,.08)", hovertemplate="%{y:.1f}%<extra></extra>"))
        for x in tb:
            fig.add_vline(x=pd.to_datetime(x), line_dash="dash", line_color=KUNING, line_width=1.4)
        st.markdown(f'<div class="panel" style="margin-bottom:0;border-bottom:0;border-radius:4px 4px 0 0"><h3>{pilih} (%)</h3><p class="ket" style="margin-bottom:0">Garis kuning = titik perubahan</p></div>', unsafe_allow_html=True)
        tampil(gaya(fig, 320))

        kiri, kanan = st.columns([1.35, 1], gap="medium")
        with kiri:
            hm = tahunan[[t for t in urut if t != "Keluhan umum proses rekrutmen"]].T
            fig = go.Figure(go.Heatmap(z=hm.values, x=hm.columns, y=hm.index, colorscale=[[0, "#262A2E"], [1, "#4F7FAE"]], showscale=False,
                                       text=[[k(v) for v in r] for r in hm.values], texttemplate="%{text}", textfont=dict(size=12, color=TEKS),
                                       hovertemplate="%{y}, %{x}: %{z:.1f}%<extra></extra>", xgap=2, ygap=2))
            fig.update_yaxes(autorange="reversed")
            st.markdown('<div class="panel" style="margin-bottom:0;border-bottom:0;border-radius:4px 4px 0 0"><h3>Porsi per tahun (%)</h3></div>', unsafe_allow_html=True)
            tampil(gaya(fig, 420))
        with kanan:
            ut = ambil("uji_tren_teks").set_index("topik") if "uji_tren_teks" in db.list_collection_names() else pd.DataFrame()
            if not ut.empty:
                sama = sum(tren.loc[t, "arah"] == ut.loc[t, "arah"] for t in urut if t in ut.index)
                rows = "".join(f'<tr><td>{t}</td><td>{status(tren.loc[t, "arah"])}</td><td>{status(ut.loc[t, "arah"])}</td></tr>' for t in urut)
                st.markdown(panel("Cek: post teks saja", f"Arah sama: <b>{sama} dari {len(urut)}</b> topik",
                                  f'<table class="t"><tr><th>Topik</th><th>Semua</th><th>Teks</th></tr>{rows}</table>'), unsafe_allow_html=True)

    # -------------------------------------------------------------- Proyeksi
    with tabs[3]:
        pr = ambil("proyeksi").set_index("topik")
        dipakai = [t for t in urut if pr.loc[t, "dipakai"]]
        tidak = [t for t in urut if not pr.loc[t, "dipakai"]]
        st.markdown(f'<h1 class="judul">Proyeksi 6 bulan</h1><div class="kpi"><div>Proyeksi dipakai<b>{len(dipakai)} dari {len(urut)} topik</b></div></div>', unsafe_allow_html=True)
        _, kol = st.columns([2.2, 1])
        pilih = kol.selectbox("Pilih topik", urut, index=urut.index("Email follow-up dan penolakan") if "Email follow-up dan penolakan" in dipakai else (urut.index(dipakai[0]) if dipakai else 0), key="pr_topik")
        p = pr.loc[pilih]
        kiri, kanan = st.columns([2.6, 1], gap="medium")
        with kiri:
            h = (b[pilih] * 100).tail(36)
            fig = go.Figure(go.Scatter(x=pd.to_datetime(h.index), y=h, line=dict(color=DATA, width=2), hovertemplate="%{y:.1f}%<extra></extra>"))
            if p["dipakai"]:
                xf = pd.to_datetime(p["bulan"])
                for band, a in [(p["b95"], .12), (p["b80"], .24)]:
                    lo, hi = [v[0] * 100 for v in band], [v[1] * 100 for v in band]
                    fig.add_trace(go.Scatter(x=list(xf) + list(xf[::-1]), y=hi + lo[::-1], fill="toself", fillcolor=f"rgba(244,180,0,{a})", line=dict(width=0), mode="lines", hoverinfo="skip"))
                fig.add_trace(go.Scatter(x=[pd.to_datetime(h.index[-1])] + list(xf), y=[h.iloc[-1]] + [v * 100 for v in p["nilai"]],
                                         mode="lines", line=dict(color=KUNING, width=1.8, dash="dash"), hovertemplate="%{y:.1f}%<extra>proyeksi</extra>"))
            st.markdown(f'<div class="panel" style="margin-bottom:0;border-bottom:0;border-radius:4px 4px 0 0"><h3>{pilih} (%)</h3><p class="ket" style="margin-bottom:0">Biru = data, kuning = proyeksi</p></div>', unsafe_allow_html=True)
            tampil(gaya(fig, 300).update_xaxes(tickformat="%m/%Y"))
        with kanan:
            if p["dipakai"]:
                isi = f"""<div class="stat" style="flex-direction:column;gap:18px;margin:0">
<div>{flap(k(p['nilai'][0] * 100) + '%')}<span class="l">{bln(p['bulan'][0])}</span></div>
<div>{flap(k(p['nilai'][-1] * 100) + '%')}<span class="l">{bln(p['bulan'][-1])}</span></div></div>"""
            else:
                isi = '<p class="ket">Tidak dipakai: cara naive lebih akurat.</p>'
            isi += f'<div class="kpi" style="margin:18px 0 0"><div>MAE SARIMA<b>{k(p["mae_sarima"] * 100, 2)}</b></div><div>MAE naive<b>{k(p["mae_naive"] * 100, 2)}</b></div></div>'
            st.markdown(panel("Hasil", "", isi), unsafe_allow_html=True)
        LABEL = {True: '<span class="st naik">SARIMA</span>', False: '<span class="st stabil">naive</span>'}
        rows = "".join(f'<tr><td>{t}</td><td class="r">{k(pr.loc[t, "mae_sarima"] * 100, 2)}</td><td class="r">{k(pr.loc[t, "mae_naive"] * 100, 2)}</td>'
                       f'<td>{LABEL[bool(pr.loc[t, "dipakai"])]}</td></tr>' for t in urut)
        st.markdown(panel("Akurasi (MAE, makin kecil makin baik)", "",
                          f'<table class="t"><tr><th>Topik</th><th class="r">MAE SARIMA</th><th class="r">MAE naive</th><th>Dipakai</th></tr>{rows}</table>'), unsafe_allow_html=True)

# ------------------------------------------------------------------ Monitor stream
with tabs[4]:
    st.markdown('<h1 class="judul">Monitor stream</h1><p class="lead" style="margin-bottom:18px">Replay post 2025–2026, 1 hari = 1 detik</p>', unsafe_allow_html=True)

    @st.fragment(run_every="5s")
    def monitor():
        jam = pd.DataFrame(list(db.stream_jam.find({}, {"_id": 0})))
        if jam.empty:
            st.info("Belum ada data stream. Jalankan stream_job.py lalu producer.py.")
            return
        jam["jam"] = pd.to_datetime(jam["jam"])
        akhir_j = jam["jam"].max()
        al = pd.DataFrame(list(db.alert.find({}, {"_id": 0})))
        st.markdown(f"""<div class="stat"><div>{flap(akhir_j.strftime('%H:%M'))}<span class="l">waktu replay, {akhir_j.day} {bln(akhir_j, True)}</span></div>
<div>{flap(ribu(jam['n'].sum()))}<span class="l">post diproses</span></div><div>{flap(len(al))}<span class="l">alert</span></div></div>""", unsafe_allow_html=True)
        if not al.empty:
            al["jam"] = pd.to_datetime(al["jam"])
        per = (jam[jam["jam"] > akhir_j - pd.Timedelta(hours=72)].groupby("jam")["n"].sum()
               .reindex(pd.date_range(akhir_j - pd.Timedelta(hours=71), akhir_j, freq="h"), fill_value=0))
        warna = [KUNING if (not al.empty and x in set(al["jam"])) else DATA for x in per.index]
        fig = go.Figure(go.Bar(x=per.index, y=per.values, marker_color=warna, hovertemplate="%{x|%d/%m %H:00}: %{y} post<extra></extra>"))
        st.markdown('<div class="panel" style="margin-bottom:0;border-bottom:0;border-radius:4px 4px 0 0"><h3>Post per jam, 72 jam terakhir</h3><p class="ket" style="margin-bottom:0">Kuning = alert</p></div>', unsafe_allow_html=True)
        tampil(gaya(fig, 230).update_xaxes(tickformat="%d/%m\n%H:00"))
        kiri, kanan = st.columns(2, gap="medium")
        with kiri:
            g = pd.DataFrame(list(db.stream_24jam.find({}, {"_id": 0})))
            if not g.empty:
                g["sampai"] = pd.to_datetime(g["sampai"])
                g = g[g["sampai"] == g["sampai"][g["sampai"] <= akhir_j + pd.Timedelta(hours=1)].max()].sort_values("n", ascending=False)
                g = g.head(8)
                fig = go.Figure(go.Bar(y=g["topik"], x=g["n"], orientation="h", marker_color=DATA, text=g["n"], textposition="outside",
                                       textfont=dict(color=TEKS), hovertemplate="%{y}: %{x} post<extra></extra>"))
                gaya(fig, 300).update_layout(hovermode="closest", bargap=.35)
                fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
                fig.update_xaxes(visible=False, tickformat="", range=[0, g["n"].max() * 1.2])
                st.markdown('<div class="panel" style="margin-bottom:0;border-bottom:0;border-radius:4px 4px 0 0"><h3>24 jam terakhir per topik</h3></div>', unsafe_allow_html=True)
                tampil(fig)
        with kanan:
            if al.empty:
                isi = '<p class="ket">Belum ada alert.</p>'
            else:
                isi = '<table class="t"><tr><th>Jam (UTC)</th><th>Topik</th><th class="r">Post</th><th class="r">Batas</th></tr>' + "".join(
                    f'<tr><td>{r.jam.strftime("%d/%m %H:00")}</td><td>{r.topik}</td><td class="r"><b>{r.n}</b></td><td class="r m">{k(r.batas, 1)}</td></tr>'
                    for r in al.sort_values("jam", ascending=False).head(8).itertuples()) + "</table>"
            st.markdown(panel("Alert", "Post per jam melebihi rata-rata + 2 SD dari 24 jam sebelumnya", isi), unsafe_allow_html=True)

    monitor()
