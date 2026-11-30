import os
import secrets
from pathlib import Path
from flask import Flask, render_template, session, request, abort, redirect, url_for, flash
import etkinlik_servisi as servis

def create_app(db_path=None):
    app = Flask(__name__)
    app.secret_key = os.environ.get('DERS_SESSION_SECRET') or secrets.token_hex(32)
    app.config['DB_PATH'] = Path(db_path) if db_path else Path(__file__).parent / 'veriler' / 'etkinlikler.db'
    servis.hazirla(app.config['DB_PATH'])

    @app.before_request
    def csrf_kontrol():
        if 'csrf_token' not in session:
            session['csrf_token'] = secrets.token_hex(24)
        if request.method == 'POST':
            token = request.form.get('csrf_token', '')
            if not secrets.compare_digest(token, session['csrf_token']):
                abort(400, 'Form süresi dolmuş olabilir. Sayfayı yenileyin.')

    @app.get('/')
    def index():
        etkinlikler = servis.listele(app.config['DB_PATH'])
        return render_template(
            'index.html',
            etkinlikler=etkinlikler,
            csrf_token=session['csrf_token'],
        )

    @app.post('/basvur')
    def basvur():
        etkinlik_id = request.form.get('etkinlik_id', '')
        ogrenci_no = request.form.get('ogrenci_no', '')

        try:
            servis.basvur(app.config['DB_PATH'], etkinlik_id, ogrenci_no)
        except ValueError as exc:
            flash(str(exc))
        else:
            flash('Başvurunuz alındı.')

        return redirect(url_for('index'), code=303)

    @app.post('/iptal')
    def iptal():
        etkinlik_id = request.form.get('etkinlik_id', '')
        ogrenci_no = request.form.get('ogrenci_no', '')

        try:
            iptal_edildi = servis.iptal(app.config['DB_PATH'], etkinlik_id, ogrenci_no)
        except ValueError as exc:
            flash(str(exc))
        else:
            if iptal_edildi:
                flash('Başvurunuz iptal edildi; kontenjan açıldı.')
            else:
                flash('İptal edilecek aktif başvuru bulunamadı.')

        return redirect(url_for('index'), code=303)

    return app

if __name__ == '__main__':
    create_app().run(host='127.0.0.1', port=int(os.environ.get('PORT', '5050')), debug=False)
