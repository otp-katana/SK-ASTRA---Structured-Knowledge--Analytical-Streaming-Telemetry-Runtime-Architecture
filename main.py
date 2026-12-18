import json
import os
import re
import time
from datetime import datetime, timezone
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import execute_values
import requests

load_dotenv()
DATABASE_URL = os.getenv("DB_URL")

if not DATABASE_URL:
    raise ValueError("HATA: .env dosyasında DB_URL bulunamadı!")

STREAM_URL = "https://stream.wikimedia.org/v2/stream/recentchange"
BATCH_SIZE = 100
FLUSH_INTERVAL = 1.0  # Maksimum bekleme süresi (saniye)

REVERT_PATTERN = re.compile(
    r"\b(rv|rvv|revert|reverted|undid|undo|vandal|vandalism|geri al|geri alındı|çıkartıldı)\b",
    re.IGNORECASE,
)

def get_target_wikis(conn):
    """dim_cografya tablosundaki aktif wiki kodlarını çeker."""
    with conn.cursor() as cur:
        cur.execute("SELECT wiki_code FROM dim_cografya;")
        return {row[0] for row in cur.fetchall()}

def insert_batch(conn, batch):
    """Biriken kayıtları tek ağ isteğiyle Neon PostgreSQL'e yazar."""
    sql = """
        INSERT INTO fact_edits (
            wiki_code, sayfa_basligi, kullanici_adi, bot_mu,
            ad_alani, kucuk_duzenleme_mi, islem_turu, geri_alma_mi,
            bayt_farki, yorum, zaman_damgasi
        ) VALUES %s
    """
    with conn.cursor() as cur:
        execute_values(cur, sql, batch)
    conn.commit()

def stream_wikimedia():
    conn = psycopg2.connect(DATABASE_URL)
    target_wikis = get_target_wikis(conn)
    print(f"[BAĞLANDI] {len(target_wikis)} hedef dil izleniyor. Maks paket: {BATCH_SIZE} | Periyot: {FLUSH_INTERVAL}s")

    headers = {"User-Agent": "WikimediaLiveBI-StudentProject/2.0 (DataEngineering)"}
    batch = []
    total_inserted = 0
    last_flush = time.monotonic()

    while True:
        try:
            with requests.get(STREAM_URL, headers=headers, stream=True, timeout=30) as resp:
                resp.raise_for_status()
                for line in resp.iter_lines(decode_unicode=True):
                    now = time.monotonic()

                    # Zaman eşiği dolduysa ve elde kayıt varsa beklemeden yaz
                    if batch and (now - last_flush) >= FLUSH_INTERVAL:
                        count = len(batch)
                        insert_batch(conn, batch)
                        total_inserted += count
                        revert_count = sum(1 for r in batch if r[7])
                        new_count = sum(1 for r in batch if r[6] == "new")
                        print(
                            f"[AKTI] +{count} kayıt yazıldı | Toplam: {total_inserted} "
                            f"(Yeni: {new_count}, Geri Alma: {revert_count})"
                        )
                        batch.clear()
                        last_flush = now

                    if not line or not line.startswith("data: "):
                        continue

                    try:
                        data = json.loads(line[6:])
                    except json.JSONDecodeError:
                        continue

                    wiki = data.get("wiki")
                    event_type = data.get("type")

                    if wiki not in target_wikis or event_type not in ("edit", "new"):
                        continue

                    length = data.get("length") or {}
                    new_len = length.get("new") or 0
                    old_len = length.get("old") or 0
                    bayt_farki = int(new_len - old_len)

                    comment_raw = (data.get("comment") or "").strip()
                    yorum = comment_raw[:250] if comment_raw else None
                    geri_alma_mi = bool(REVERT_PATTERN.search(comment_raw))

                    ts_unix = data.get("timestamp")
                    zaman = (
                        datetime.fromtimestamp(ts_unix, tz=timezone.utc)
                        if ts_unix
                        else datetime.now(timezone.utc)
                    )

                    record = (
                        wiki,
                        (data.get("title") or "Bilinmeyen Sayfa")[:500],
                        (data.get("user") or "Anonim")[:120],
                        bool(data.get("bot", False)),
                        int(data.get("namespace", 0)),
                        bool(data.get("minor", False)),
                        event_type,
                        geri_alma_mi,
                        bayt_farki,
                        yorum,
                        zaman,
                    )
                    batch.append(record)

                    if len(batch) >= BATCH_SIZE:
                        count = len(batch)
                        insert_batch(conn, batch)
                        total_inserted += count
                        revert_count = sum(1 for r in batch if r[7])
                        new_count = sum(1 for r in batch if r[6] == "new")
                        print(
                            f"[AKTI] +{count} kayıt yazıldı | Toplam: {total_inserted} "
                            f"(Yeni: {new_count}, Geri Alma: {revert_count})"
                        )
                        batch.clear()
                        last_flush = time.monotonic()

        except KeyboardInterrupt:
            if batch:
                insert_batch(conn, batch)
                print(f"\n[DURDURULDU] Kalan {len(batch)} kayıt güvenle kaydedildi.")
            conn.close()
            break
        except Exception as e:
            print(f"[UYARI] Akış kesildi ({e}), 3 saniye içinde yeniden bağlanılıyor...")
            time.sleep(3)
            if conn.closed:
                conn = psycopg2.connect(DATABASE_URL)

if __name__ == "__main__":
    stream_wikimedia()
