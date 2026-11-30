# Kampüs Etkinlik Başvuru Sistemi
Bu proje yerel ders uygulamasıdır. Yalnız örnek öğrenci numaraları kullanın.
Başlangıçta GET / etkinlikleri listeler. Flask + SQLite korunacak; yeni bağımlılık eklenmeyecek.
## Ürün kuralları
- Öğrenci numarası 3–20 ASCII rakamdan oluşmalı; baştaki sıfırlar korunmalı.
- POST /basvur alanları: etkinlik_id, ogrenci_no, csrf_token.
- POST /iptal aynı alanları kullanır. Mevcut CSRF mekanizmasını koru.
- Kapasite aşılmamalı. Aynı öğrenci aynı etkinliğe iki aktif başvuru yapamaz.
- Aynı öğrenci farklı etkinliklere başvurabilir.
- İptal aktif kaydı kaldırır ve bir yer açar. Olmayan iptal sayıları değiştirmez.
- Başvurular SQLite içinde kalıcı olmalı; tekrar başlatmada silinmemeli.
- Arayüzde kalan kontenjan ve anlaşılır işlem mesajları bulunmalı. Her etkinlik article etiketi içinde olmalı ve kalan yer "N yer kaldı" biçiminde gösterilmeli; etkinlik sırası kimlik artan sıra olmalı.
- Geçersiz etkinlik kimliği, öğrenci numarası ve olmayan etkinlik kontrollü reddedilmeli.
- CSRF hataları 400 dönmeli; diğer POST işlemlerinden sonra HTTP 303 redirect ile ana sayfaya dön. GET işlemi veri değiştirmemeli.
- Veritabanı yolu create_app(db_path=None) ile test için seçilebilir kalmalı.
- İki eşzamanlı başvurunun son koltuğu paylaşmasına izin verme: kontrol ve yazma aynı transaction içinde olmalı.
## Kapsam
Giriş sistemi, ödeme, gerçek kişisel veri ve internet yayını yoktur. Başkasının numarasıyla işlem yapmayı önleyen kimlik doğrulama eklenmemiştir; üretim sistemi değildir.
