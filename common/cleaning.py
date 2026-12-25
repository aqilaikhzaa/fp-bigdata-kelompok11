import html
import re
import unicodedata

from pyspark.sql import Window
from pyspark.sql import functions as F
from pyspark.sql import types as T

# penanda post kosong / dihapus dari Reddit
PLACEHOLDER = ["[removed]", "[deleted]", "[deleted by user]", "[ removed by reddit ]",
               "[ removed by moderator ]", "[image processing failed]"]
FLAIR_DIBUANG = ["Karma-bot", "Repost"]
_ZW = re.compile("[\u200b\u200c\u200d\u2060\ufeff]")

# kolom yang dibutuhkan dari data mentah
KOLOM = ["id", "created_utc", "title", "selftext", "is_self", "num_comments", "score",
         "over_18", "link_flair_text", "removed_by_category", "distinguished",
         "stickied", "pinned", "crosspost_parent"]


@F.udf(T.StringType())
def normalisasi(x):
    # entitas HTML didekode, unicode diseragamkan (NFKC), karakter tak terlihat dibuang
    if x is None:
        return ""
    x = unicodedata.normalize("NFKC", html.unescape(html.unescape(x)))
    x = _ZW.sub("", x)
    return "" if x.strip().lower() in PLACEHOLDER else x


def lengkapi_kolom(df):
    # kolom yang tidak selalu ada di data mentah ditambahkan sebagai null
    for k in KOLOM:
        if k not in df.columns:
            df = df.withColumn(k, F.lit(None).cast("string"))
    return df.select(*KOLOM)


def langkah_saring():
    # setiap langkah: (nama, kondisi baris yang DISIMPAN)
    st = F.lower(F.trim(F.coalesce(F.col("selftext"), F.lit(""))))
    tt = F.lower(F.trim(F.coalesce(F.col("title"), F.lit(""))))
    return [
        ("Buang post dihapus penulis / moderator / Reddit",
         ~st.isin("[removed]", "[deleted]") & ~tt.isin("[deleted by user]", "[removed]", "[deleted]")
         & F.col("removed_by_category").isNull()),
        ("Buang post moderator (pengumuman/sticky)",
         F.col("distinguished").isNull()
         & ~F.coalesce(F.col("stickied").cast("boolean"), F.lit(False))
         & ~F.coalesce(F.col("pinned").cast("boolean"), F.lit(False))),
        ("Buang crosspost", F.col("crosspost_parent").isNull()),
        ("Buang flair Karma-bot dan Repost",
         ~F.coalesce(F.col("link_flair_text"), F.lit("")).isin(*FLAIR_DIBUANG)),
    ]


def saring(df):
    # post yang bukan keluhan asli dibuang
    for _, kondisi in langkah_saring():
        df = df.filter(kondisi)
    return df


def bersihkan_teks(df):
    # teks_asli untuk dibaca manusia, teks untuk TF-IDF
    asli = F.regexp_replace(F.concat_ws("\n\n", normalisasi("title"), normalisasi("selftext")),
                            r"^\s+|\s+$", "")
    x = F.regexp_replace(F.col("teks_asli"), r"\[([^\]]*)\]\([^)]*\)", "$1")
    x = F.regexp_replace(x, r"https?://\S+|www\.\S+", " ")
    x = F.regexp_replace(x, r"(?m)(\*\*|__|~~|`|^\s*>+|^\s*#+\s|^\s*[-*+]\s)", " ")
    x = F.lower(x)
    x = F.regexp_replace(x, "[\u2019\u2018`]", "'")
    x = F.regexp_replace(x, "[^a-z0-9' ]", " ")
    x = F.regexp_replace(F.regexp_replace(x, r"\s+", " "), r"^ | $", "")
    return (df
            .withColumn("teks_asli", asli)
            .withColumn("ada_url", F.col("teks_asli").rlike(r"https?://\S+|www\.\S+"))
            .withColumn("teks", x)
            .withColumn("jumlah_kata", F.when(F.col("teks") == "", 0)
                        .otherwise(F.size(F.split("teks", " "))))
            .withColumn("waktu", F.col("created_utc").cast("long").cast("timestamp"))
            .withColumn("bulan", F.date_format("waktu", "yyyy-MM"))
            .withColumn("jenis_post", F.when(F.col("is_self").cast("boolean") == F.lit(False), "gambar/link")
                        .otherwise("teks"))
            .filter(F.col("jumlah_kata") >= 3))


def buang_kembar(df, min_kata=8):
    # teks identik (>= min_kata) dianggap repost/spam; yang paling awal disimpan
    w = Window.partitionBy("teks").orderBy("created_utc", "id")
    return (df.withColumn("_urut", F.row_number().over(w))
              .filter((F.col("jumlah_kata") < min_kata) | (F.col("_urut") == 1))
              .drop("_urut"))


KOLOM_HASIL = ["id", "created_utc", "waktu", "bulan", "jenis_post", "teks_asli", "teks",
               "jumlah_kata", "ada_url", "num_comments", "score", "over_18", "link_flair_text"]


def bersihkan(df, batch=True):
    # dipakai batch dan stream; buang kembar hanya di batch
    df = bersihkan_teks(saring(lengkapi_kolom(df)))
    if batch:
        df = buang_kembar(df)
    return df.select(*KOLOM_HASIL)
