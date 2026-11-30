import sqlite3
from pathlib import Path

ETKINLIKLER = [(1, 'Yapay Zekâ Atölyesi', '2026-12-07', 2), (2, 'Oyun Geliştirme Buluşması', '2026-12-08', 4), (3, 'Açık Kaynak Günü', '2026-12-09', 6)]

def baglan(yol):
    con = sqlite3.connect(str(yol), timeout=10)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    return con

def hazirla(yol):
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    con = baglan(yol)
    try:
        con.execute('CREATE TABLE IF NOT EXISTS etkinlikler (id INTEGER PRIMARY KEY, ad TEXT NOT NULL, tarih TEXT NOT NULL, kapasite INTEGER NOT NULL CHECK(kapasite >= 0))')
        con.executemany('INSERT OR IGNORE INTO etkinlikler VALUES (?,?,?,?)', ETKINLIKLER)
        con.commit()
    finally:
        con.close()

def listele(yol):
    con = baglan(yol)
    try:
        return [dict(r) for r in con.execute('SELECT * FROM etkinlikler ORDER BY tarih,id')]
    finally:
        con.close()
