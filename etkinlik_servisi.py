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
        con.execute('CREATE TABLE IF NOT EXISTS basvurular (id INTEGER PRIMARY KEY, etkinlik_id INTEGER NOT NULL REFERENCES etkinlikler(id), ogrenci_no TEXT NOT NULL, UNIQUE(etkinlik_id, ogrenci_no))')
        con.executemany('INSERT OR IGNORE INTO etkinlikler VALUES (?,?,?,?)', ETKINLIKLER)
        con.commit()
    finally:
        con.close()

def iptal(yol, etkinlik_id, ogrenci_no):
    etkinlik_id = _dogrula(etkinlik_id, ogrenci_no)

    con = baglan(yol)
    try:
        con.execute('BEGIN IMMEDIATE')
        etkinlik = con.execute(
            'SELECT 1 FROM etkinlikler WHERE id = ?',
            (etkinlik_id,),
        ).fetchone()
        if etkinlik is None:
            raise ValueError('Etkinlik bulunamadı.')

        cursor = con.execute(
            'DELETE FROM basvurular WHERE etkinlik_id = ? AND ogrenci_no = ?',
            (etkinlik_id, ogrenci_no),
        )
        con.commit()
        return cursor.rowcount == 1
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

def listele(yol):
    con = baglan(yol)
    try:
        return [
            dict(r)
            for r in con.execute(
                '''
                SELECT e.*, e.kapasite - COUNT(b.id) AS kalan
                FROM etkinlikler AS e
                LEFT JOIN basvurular AS b ON b.etkinlik_id = e.id
                GROUP BY e.id
                ORDER BY e.id
                '''
            )
        ]
    finally:
        con.close()

def _dogrula(etkinlik_id, ogrenci_no):
    if not isinstance(ogrenci_no, str) or not (3 <= len(ogrenci_no) <= 20) or not ogrenci_no.isascii() or not ogrenci_no.isdigit():
        raise ValueError('Öğrenci numarası 3–20 ASCII rakamdan oluşmalıdır.')

    try:
        etkinlik_id = int(etkinlik_id)
    except (TypeError, ValueError):
        raise ValueError('Geçersiz etkinlik.')

    return etkinlik_id

def basvur(yol, etkinlik_id, ogrenci_no):
    etkinlik_id = _dogrula(etkinlik_id, ogrenci_no)

    con = baglan(yol)
    try:
        con.execute('BEGIN IMMEDIATE')
        etkinlik = con.execute(
            'SELECT kapasite FROM etkinlikler WHERE id = ?',
            (etkinlik_id,),
        ).fetchone()
        if etkinlik is None:
            raise ValueError('Etkinlik bulunamadı.')

        mevcut = con.execute(
            'SELECT 1 FROM basvurular WHERE etkinlik_id = ? AND ogrenci_no = ?',
            (etkinlik_id, ogrenci_no),
        ).fetchone()
        if mevcut:
            raise ValueError('Bu etkinliğe zaten başvurdunuz.')

        sayi = con.execute(
            'SELECT COUNT(*) FROM basvurular WHERE etkinlik_id = ?',
            (etkinlik_id,),
        ).fetchone()[0]
        if sayi >= etkinlik['kapasite']:
            raise ValueError('Etkinlikte boş kontenjan kalmadı.')

        con.execute(
            'INSERT INTO basvurular (etkinlik_id, ogrenci_no) VALUES (?, ?)',
            (etkinlik_id, ogrenci_no),
        )
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()
