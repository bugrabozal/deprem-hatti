import duckdb
from datetime import timezone

DB_DOSYASI = "depremler.duckdb"


def baglan():
    con = duckdb.connect(DB_DOSYASI)
    con.execute("""
        CREATE TABLE IF NOT EXISTS ham_depremler (
            kaynak VARCHAR,
            zaman TIMESTAMP,
            enlem DOUBLE,
            boylam DOUBLE,
            derinlik DOUBLE,
            buyukluk DOUBLE,
            yer VARCHAR,
            alinma_zamani TIMESTAMP DEFAULT current_timestamp,
            PRIMARY KEY (kaynak, zaman, enlem, boylam)
        )
    """)
    return con


def toplam_say(con):
    return con.execute("SELECT count(*) FROM ham_depremler").fetchone()[0]


def kaydet(con, depremler):
    """Kayıtları ekler, zaten olanları atlar. Yeni eklenen sayısını döndürür."""
    once = toplam_say(con)
    for d in depremler:
        zaman = d["zaman"].astimezone(timezone.utc).replace(tzinfo=None)
        con.execute(
            "INSERT OR IGNORE INTO ham_depremler "
            "(kaynak, zaman, enlem, boylam, derinlik, buyukluk, yer) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            [d["kaynak"], zaman, d["enlem"], d["boylam"],
             d["derinlik"], d["buyukluk"], d["yer"]])
    return toplam_say(con) - once