"""Stream job: Kafka -> cleaning -> cluster -> hitungan per jam dan per 24 jam -> MongoDB.

Dijalankan dari folder utama repo di dalam container spark (lihat README):
    spark-submit --jars <4 file jar di folder jars/> stream/stream_job.py
"""
import os, shutil, sys, time
sys.path.append(os.getcwd())
os.environ["TZ"] = "UTC"   # waktu yang diambil dari Spark dibaca sebagai UTC
time.tzset()
from datetime import timedelta

import numpy as np
from pyspark.sql import SparkSession, functions as F
from pyspark.ml import PipelineModel
from pymongo import MongoClient
from common.cleaning import bersihkan

SKEMA = ("id STRING, created_utc LONG, title STRING, selftext STRING, is_self BOOLEAN, "
         "num_comments LONG, score LONG, over_18 BOOLEAN, link_flair_text STRING, "
         "removed_by_category STRING, distinguished STRING, stickied BOOLEAN, "
         "pinned BOOLEAN, crosspost_parent STRING")
# alert hanya untuk jam dengan minimal sekian post; tanpa batas ini alert muncul hampir setiap jam
MIN_ALERT = int(os.environ.get("MIN_ALERT", 8))


def buat_spark():
    # konektor Kafka diberikan lewat spark-submit --jars (lihat README)
    return (SparkSession.builder.appName("stream")
            .config("spark.sql.session.timeZone", "UTC")
            .config("spark.sql.shuffle.partitions", "4")
            .getOrCreate())


def baca_kafka(spark, server):
    # extract: pesan Kafka berisi JSON mentah satu post
    return (spark.readStream.format("kafka")
            .option("kafka.bootstrap.servers", server)
            .option("subscribe", "reddit_raw")
            .option("startingOffsets", "earliest").load()
            .select(F.col("value").cast("string").alias("value")))


def jalankan(spark, sumber, db, folder="."):
    # sumber: DataFrame streaming dengan satu kolom teks "value" berisi JSON mentah
    mentah = sumber.select(F.from_json("value", SKEMA).alias("p")).select("p.*")

    # transform: cleaning sama dengan batch (tanpa buang kembar)
    masuk = bersihkan(mentah, batch=False)

    # model dan nama cluster yang sama dengan batch (hasil notebook 03)
    model = PipelineModel.load(f"{folder}/models/clustering")
    info = spark.read.parquet(f"{folder}/data/processed/cluster_info").collect()
    peta = F.create_map(*[x for r in info for x in (F.lit(int(r["cluster"])), F.lit(r["nama_cluster"]))])

    per_topik = (model.transform(masuk)
                 .filter(F.size("kata") >= 5)
                 .select("waktu", peta[F.col("cluster")].alias("topik"))
                 .withWatermark("waktu", "2 hours"))

    per_jam = per_topik.groupBy(F.window("waktu", "1 hour"), "topik").count()
    geser = per_topik.groupBy(F.window("waktu", "24 hours", "1 hour"), "topik").count()

    def simpan_jam(batch, _):
        rows = batch.select(F.col("window.start").alias("jam"), "topik", "count").collect()
        if not rows:
            return
        for r in rows:
            db.stream_jam.update_one({"jam": r["jam"], "topik": r["topik"]},
                                     {"$set": {"n": r["count"]}}, upsert=True)
        # alert: jumlah 1 jam > rata-rata + 2 SD dari 24 jam sebelumnya (jam kosong = 0) dan >= MIN_ALERT
        for r in rows:
            awal = r["jam"] - timedelta(hours=24)
            ada = {d["jam"]: d["n"] for d in db.stream_jam.find(
                {"topik": r["topik"], "jam": {"$gte": awal, "$lt": r["jam"]}})}
            n = [ada.get(r["jam"] - timedelta(hours=k), 0) for k in range(1, 25)]
            batas = float(np.mean(n) + 2 * np.std(n))
            if r["count"] >= MIN_ALERT and r["count"] > batas:
                db.alert.update_one({"jam": r["jam"], "topik": r["topik"]},
                                    {"$set": {"n": r["count"], "batas": round(batas, 2)}}, upsert=True)

    def simpan_24(batch, _):
        rows = batch.select(F.col("window.end").alias("sampai"), "topik", "count").collect()
        for r in rows:
            db.stream_24jam.update_one({"sampai": r["sampai"], "topik": r["topik"]},
                                       {"$set": {"n": r["count"]}}, upsert=True)

    # load: hasil bersih ke Parquet, hitungan ke MongoDB
    q0 = (masuk.writeStream.format("parquet").option("path", f"{folder}/data/interim/stream")
          .option("checkpointLocation", f"{folder}/chk/interim").outputMode("append").start())
    q1 = (per_jam.writeStream.outputMode("update").foreachBatch(simpan_jam)
          .option("checkpointLocation", f"{folder}/chk/jam").start())
    q2 = (geser.writeStream.outputMode("update").foreachBatch(simpan_24)
          .option("checkpointLocation", f"{folder}/chk/24jam").start())
    return [q0, q1, q2]


if __name__ == "__main__":
    spark = buat_spark()
    spark.sparkContext.setLogLevel("WARN")
    db = MongoClient(os.environ.get("MONGO_URI", "mongodb://mongo:27017"))["fp"]
    # replay selalu dimulai dari awal: hasil dan checkpoint lama dihapus
    for k in ["stream_jam", "stream_24jam", "alert"]:
        db[k].delete_many({})
    for d in ["chk", "data/interim/stream"]:
        shutil.rmtree(d, ignore_errors=True)
    jalankan(spark, baca_kafka(spark, os.environ.get("KAFKA_SERVER", "kafka:9092")), db)
    print("Stream berjalan. Tekan Ctrl+C untuk berhenti.")
    spark.streams.awaitAnyTermination()
