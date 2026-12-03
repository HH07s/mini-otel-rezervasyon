# Mini Otel Rezervasyon Sistemi — Mimari ve Ekip Planı

> Bu doküman **kod içermez**. Sınıfları, dosyaları, fonksiyon isimlerini, sorumlulukları ve
> algoritmaların mantığını anlatır. Gövdeleri siz yazacaksınız.

---

## 0. Yönergeden çıkan kritik noktalar (puanlama odaklı)

| Kriter | Puan | Bu planda karşılığı |
|---|---|---|
| OOP + kod organizasyonu | **15** | Katmanlı mimari: `models` / `core` / `ui`, her şey sınıf |
| Müşteri paneli | **15** | `ui/musteri_paneli.py` + `core/otel.py` |
| Admin paneli | **15** | `ui/admin/*` + `core/istatistik.py` |
| Rezervasyon algoritması + tarih çakışması | **15** | `Otel.tarihler_cakisiyor_mu`, `oda_musait_mi`, `uygun_odalari_bul` |
| Tkinter arayüz | 10 | Frame geçişleri, Treeview tabloları, Notebook |
| Dosya işlemleri (JSON) | 10 | `core/veri_deposu.py` |
| Hata kontrolü | 5 | `core/dogrulama.py` + özel Exception sınıfları |
| Rapor | 5 | Bölüm 8 |
| **Kod hâkimiyeti** | **10** | Herkes tüm sistemi anlatabilmeli → çapraz kod incelemesi |

**Dikkat:** Puan tablosunda "OOP kullanımı" ilk sırada. Yani fonksiyon yığını değil, **sınıf tabanlı** bir yapı bekleniyor.

Teslim: kaynak kod + JSON dosyaları + **sunum** + **detaylı rapor (akış şemaları zorunlu)**.

---

## 1. Genel mimari (katmanlar)

```
┌─────────────────────────────────────────────────────────────┐
│                     UI KATMANI (tkinter)                     │
│  App ─► AnaEkran ─► MusteriPaneli                             │
│                 └─► AdminGiris ─► AdminPaneli (6 sayfa)        │
│  Görev: kullanıcıdan veri al, servisi çağır, sonucu göster,  │
│         hatayı messagebox ile göster. HİÇ hesap yapmaz.       │
└───────────────────────────┬─────────────────────────────────┘
                            │ sadece metot çağırır
┌───────────────────────────▼─────────────────────────────────┐
│                  CORE / SERVİS KATMANI (iş mantığı)          │
│  Otel (oda + rezervasyon işlemleri, algoritmalar)            │
│  IstatistikServisi (doluluk, gelir)   YetkiServisi (admin)   │
│  dogrulama (giriş kontrolleri + özel hatalar)                │
│  Görev: kurallar burada. tkinter IMPORT ETMEZ.               │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│     MODELS (Oda, Musteri, Rezervasyon)   +   VeriDeposu      │
│  Görev: veriyi temsil et, dict'e çevir / dict'ten oluştur;   │
│         JSON dosyalarını oku/yaz.                            │
└───────────────────────────┬─────────────────────────────────┘
                            ▼
                 data/odalar.json, rezervasyonlar.json, admin.json
```

**Altın kural (sunumda söyleyin):**
- UI dosyaları **asla** `json` açmaz, **asla** tarih çakışması hesaplamaz.
- Core dosyaları **asla** `tkinter` / `messagebox` import etmez. Hata olursa **exception fırlatır**, UI yakalar.
- Böylece algoritmayı arayüz olmadan test edebilirsiniz (ayrı bir `test_*.py` ile konsoldan).

---

## 2. Klasör yapısı

```
MiniOtel/
├── main.py                      # Sadece App'i oluşturup mainloop başlatır
├── config.py                    # Sabitler: dosya yolları, tarih formatı, oda tipleri, renkler
├── data/
│   ├── odalar.json
│   ├── rezervasyonlar.json
│   └── admin.json
├── models/
│   ├── __init__.py
│   ├── oda.py                   # class Oda
│   ├── musteri.py               # class Musteri
│   └── rezervasyon.py           # class Rezervasyon
├── core/
│   ├── __init__.py
│   ├── hatalar.py               # Özel exception sınıfları
│   ├── dogrulama.py             # Girdi doğrulama fonksiyonları
│   ├── veri_deposu.py           # class VeriDeposu (JSON I/O)
│   ├── otel.py                  # class Otel (ANA İŞ MANTIĞI)
│   ├── istatistik.py            # class IstatistikServisi
│   └── yetki.py                 # class YetkiServisi
├── ui/
│   ├── __init__.py
│   ├── app.py                   # class App(tk.Tk) — sayfa yöneticisi
│   ├── ortak.py                 # Tablo bileşeni, form yardımcıları, stiller
│   ├── ana_ekran.py             # class AnaEkran
│   ├── musteri_paneli.py        # class MusteriPaneli (+ sekme sınıfları)
│   ├── admin_giris.py           # class AdminGiris
│   └── admin/
│       ├── __init__.py
│       ├── admin_paneli.py      # class AdminPaneli (sol menü + içerik)
│       ├── ozet_sayfasi.py
│       ├── oda_yonetimi.py
│       ├── rezervasyon_yonetimi.py
│       ├── musteri_listesi.py
│       ├── doluluk_sayfasi.py
│       └── istatistik_sayfasi.py
└── tests/
    └── test_algoritma.py        # Konsoldan algoritma senaryoları (opsiyonel ama rapor için altın)
```

**Bağımlılık yönü:** `ui → core → models`. Ters yönde import YOK.

---

## 3. Veri tasarımı (JSON şeması)

Tarihleri JSON'da **"YYYY-AA-GG" string** olarak saklayın (`"2026-11-10"`). Program içinde
`datetime.date` nesnesine çevirip karşılaştırın. (String karşılaştırması bu formatta tesadüfen
doğru çalışır ama hocaya "date nesnesine çevirdik" demek daha sağlam.)

**data/odalar.json** — liste
```json
[
  {"no": 101, "tip": "Tek Kişilik", "kapasite": 1, "fiyat": 1500},
  {"no": 102, "tip": "Çift Kişilik", "kapasite": 2, "fiyat": 2200},
  {"no": 201, "tip": "Aile Odası", "kapasite": 4, "fiyat": 3500},
  {"no": 301, "tip": "Suit", "kapasite": 3, "fiyat": 5000}
]
```

**data/rezervasyonlar.json** — liste; müşteri bilgisi **rezervasyonun içinde gömülü**
```json
[
  {
    "no": "RZ-0001",
    "musteri": {"ad": "Ali", "soyad": "Yılmaz", "telefon": "05321234567"},
    "oda_no": 101,
    "giris": "2026-11-10",
    "cikis": "2026-11-15",
    "kisi": 1,
    "gece": 5,
    "toplam": 7500,
    "durum": "Aktif",
    "olusturma": "2026-11-01 14:22"
  }
]
```

**data/admin.json**
```json
{"kullanici": "admin", "sifre": "<sha256 özeti veya düz şifre>"}
```

**Neden ayrı `musteriler.json` yok?** Yönerge "rezervasyon oluşturmuş müşterileri" görmek istiyor.
Müşteri listesi rezervasyonlardan **türetilir** → veri tekrarı ve tutarsızlık olmaz. Raporda bunu
"tasarım kararı" olarak anlatın. (İsterseniz ayrı dosya da tutabilirsiniz; ama o zaman iki dosyayı
senkron tutmak zorundasınız.)

**Neden toplam/gece saklanıyor?** Oda fiyatı sonradan değişirse eski rezervasyonun ücreti
değişmemeli. Rezervasyon anındaki fiyat "dondurulur".

---

## 4. Sınıflar ve sorumlulukları

### 4.1 models/

**Oda**
| Üye | Açıklama |
|---|---|
| `no, tip, kapasite, fiyat` | özellikler |
| `to_dict()` | JSON'a yazılacak sözlüğü döner |
| `from_dict(d)` | **@classmethod** — sözlükten Oda nesnesi üretir |
| `__str__` | "101 - Tek Kişilik (1 kişi) 1500 TL" gibi |

**Musteri**: `ad, soyad, telefon`, `tam_ad` (@property), `to_dict / from_dict`.

**Rezervasyon**
| Üye | Açıklama |
|---|---|
| `no, musteri (Musteri), oda_no, giris (date), cikis (date), kisi, gece, toplam, durum` | |
| `aktif_mi()` | durum == "Aktif" |
| `iptal_et()` | durumu "İptal" yapar |
| `tarihte_konakliyor_mu(tarih)` | giris ≤ tarih < cikis (doluluk için) |
| `to_dict()` | date → string çevirerek |
| `from_dict(d)` | string → date çevirerek, içteki musteri'yi Musteri'ye çevirerek |

### 4.2 core/hatalar.py — Özel exception hiyerarşisi (OOP + hata yönetimi puanı)

```
OtelHatasi (Exception)
├── DogrulamaHatasi      # yanlış format, negatif sayı, boş alan, çıkış<giriş
├── BulunamadiHatasi     # olmayan oda / rezervasyon no
├── KapasiteHatasi       # kişi > kapasite
├── CakismaHatasi        # oda o tarihlerde dolu
├── OdaSilinemezHatasi   # aktif rezervasyonu olan oda
└── YetkiHatasi          # yanlış admin bilgisi
```
UI tarafında tek bir `try ... except OtelHatasi as e:` → `messagebox.showerror(..., str(e))`
ile hepsini yakalarsınız. Program asla çökmez.

### 4.3 core/dogrulama.py — saf fonksiyonlar

| Fonksiyon | Girdi → Çıktı | Fırlattığı hata |
|---|---|---|
| `tarih_coz(metin)` | "10.11.2026" → `date` | DogrulamaHatasi (strptime ValueError'ını yakalayıp çevir) |
| `tarih_araligi_dogrula(giris, cikis, gecmise_izin=False)` | — | çıkış ≤ giriş, giriş < bugün |
| `pozitif_tamsayi(metin, alan_adi)` | "3" → 3 | harf, 0, negatif |
| `pozitif_sayi(metin, alan_adi)` | fiyat için float | |
| `bos_olmayan(metin, alan_adi)` | strip'li metin | boş alan |
| `telefon_dogrula(metin)` | "05xx..." | 10-11 hane, sadece rakam |
| `ad_dogrula(metin)` | | rakam içeriyorsa |

### 4.4 core/veri_deposu.py — VeriDeposu

| Metot | Görev |
|---|---|
| `__init__(klasor)` | dosya yollarını `config`'den kurar |
| `_json_oku(yol, varsayilan)` | dosya yoksa / bozuksa varsayılanı döner (**FileNotFoundError, json.JSONDecodeError** yakala) |
| `_json_yaz(yol, veri)` | `encoding="utf-8"`, `ensure_ascii=False`, `indent=2` |
| `odalari_yukle() / odalari_kaydet(liste)` | Oda nesneleri ↔ JSON |
| `rezervasyonlari_yukle() / rezervasyonlari_kaydet(liste)` | |
| `admin_bilgisi_yukle()` | |

**Tuzak:** Farklı bilgisayarda çalışma şartı var. Dosya yolunu `"data/odalar.json"` diye göreli
yazarsanız, program başka klasörden çalıştırılınca bulamaz. `config.py`'de `__file__`'dan
yola çıkarak **mutlak yol** üretin (`os.path.dirname(os.path.abspath(__file__))`).

**İlk çalıştırma:** `odalar.json` yoksa örnek 15-20 odalık bir başlangıç listesi oluşturup kaydedin.

### 4.5 core/otel.py — Otel (PROJENİN KALBİ)

Program açılınca **bir kere** oluşturulur, bütün ekranlar **aynı nesneyi** kullanır.

| Metot | Görev |
|---|---|
| `__init__(depo)` | `self.odalar` (liste veya `{no: Oda}` sözlüğü) ve `self.rezervasyonlar` yüklenir |
| `_kaydet()` | Her değişiklikten sonra çağrılır → depo'ya yazar |
| **Oda işlemleri** | |
| `odalari_getir(tip=None)` | filtreli/filtresiz liste |
| `oda_bul(no)` | yoksa **BulunamadiHatasi** |
| `oda_ekle(no, tip, kapasite, fiyat)` | aynı no varsa hata |
| `oda_guncelle(no, tip, kapasite, fiyat)` | kapasite düşürülürse mevcut aktif rezervasyonları bozuyor mu? (bonus kontrol) |
| `oda_sil(no)` | aktif & bitmemiş rezervasyonu varsa **OdaSilinemezHatasi** |
| **Algoritmalar** | |
| `tarihler_cakisiyor_mu(g1, c1, g2, c2)` | **@staticmethod**, bool |
| `oda_musait_mi(oda_no, giris, cikis, haric_rez_no=None)` | bool |
| `uygun_odalari_bul(giris, cikis, kisi)` | Oda listesi |
| `gece_sayisi(giris, cikis)` | int |
| `ucret_hesapla(oda, giris, cikis)` | (gece, toplam) |
| **Rezervasyon işlemleri** | |
| `rezervasyon_onizle(oda_no, giris, cikis, kisi)` | onay ekranı için dict: oda, tarihler, gece, gecelik fiyat, toplam. Kayıt YAPMAZ |
| `rezervasyon_olustur(musteri, oda_no, giris, cikis, kisi)` | tüm kontroller → yeni no → ekle → kaydet → Rezervasyon döner |
| `_yeni_rez_no()` | "RZ-0001" formatında, mevcutların **en büyüğü + 1** (len()+1 değil!) |
| `rezervasyon_bul(no)` | yoksa hata |
| `rezervasyon_iptal(no)` | zaten iptalse hata; değilse durum="İptal" → kaydet |
| `rezervasyon_guncelle(no, oda_no, giris, cikis, kisi)` | **haric_rez_no=no** ile müsaitlik kontrolü, ücreti yeniden hesapla |
| `rezervasyon_ara(anahtar)` | no / ad soyad / telefon / oda no içinde arama |
| `musterileri_getir()` | rezervasyonlardan müşteri satırları türetir |

### 4.6 core/istatistik.py — IstatistikServisi(otel)

Hiçbir değer sabit yazılmaz; hepsi `otel.odalar` ve `otel.rezervasyonlar`'dan hesaplanır.

| Metot | Görev |
|---|---|
| `dolu_odalar(tarih)` | o tarihte konaklayan aktif rezervasyonların odaları |
| `bos_odalar(tarih)` | tüm odalar − dolu odalar |
| `doluluk_orani(tarih)` | dolu / toplam × 100 (oda 0 ise sıfıra bölme kontrolü!) |
| `oteldeki_musteriler(tarih)` | |
| `ozet(tarih)` | dict: toplam oda, dolu, boş, aktif rez, toplam müşteri, toplam gelir |
| `toplam_gelir()` | **iptaller hariç** |
| `rez_sayilari()` | toplam / aktif / iptal |
| Bonus | `en_populer_oda_tipi()`, `en_cok_rezerve_oda()`, `tipe_gore_gelir()`, `aylik_gelir()` (sözlükle gruplama — güzel bir dict alıştırması) |

### 4.7 core/yetki.py — YetkiServisi

`giris_yap(kullanici, sifre)` → doğruysa True, değilse **YetkiHatasi**.
Bonus: şifreyi `hashlib.sha256` ile saklayın; 3 yanlış denemede 30 sn kilit.

---

## 5. Algoritmalar (raporda "kendi ifadenizle" anlatılacak kısım)

### 5.1 Tarih çakışması
Rezervasyonu **yarı açık aralık** olarak düşünün: `[giris, cikis)` — giriş günü dahil, çıkış günü hariç
(çünkü çıkış günü oda boşalır).

İki aralık **çakışır** ⇔ `g1 < c2` **ve** `g2 < c1`

Kontrol tablosu (testlerinizde kullanın):
| Mevcut | Yeni | Beklenen |
|---|---|---|
| 10–15 Kas | 12–17 Kas | ÇAKIŞIR |
| 10–15 Kas | 15–18 Kas | çakışmaz (çıkış günü giriş) |
| 10–15 Kas | 05–10 Kas | çakışmaz |
| 10–15 Kas | 08–20 Kas | ÇAKIŞIR (kapsıyor) |
| 10–15 Kas | 11–13 Kas | ÇAKIŞIR (içinde) |
| 10–15 Kas (İptal) | 12–17 Kas | çakışmaz (iptal sayılmaz) |

Bu formülün neden doğru olduğunu tersinden düşünün: iki aralık **çakışmaz** ⇔ yeni olan eskisi
bitince başlar (`g2 ≥ c1`) **veya** eskisi başlamadan biter (`c2 ≤ g1`). Bunun değilini alın.

### 5.2 Oda müsait mi
```
oda_musait_mi(oda_no, giris, cikis, haric):
  her rezervasyon r için:
     r aktif değilse → atla
     r.no == haric ise → atla        (güncellemede kendisiyle çakışmasın)
     r.oda_no != oda_no ise → atla
     tarihler çakışıyorsa → False döndür
  döngü bitti → True
```

### 5.3 Uygun oda arama
```
1. Tarihleri ve kişi sayısını doğrula
2. her oda için:
     kapasite < kişi → ele
     oda_musait_mi değil → ele
     kalan → sonuç listesine ekle
3. listeyi (fiyata göre) sırala, döndür
```

### 5.4 Rezervasyon oluşturma (sıra önemli)
```
1. Alanları doğrula (ad, soyad, telefon, sayılar, tarihler)
2. Oda var mı?               → BulunamadiHatasi
3. kişi ≤ kapasite mi?       → KapasiteHatasi
4. oda_musait_mi?            → CakismaHatasi
5. gece = (cikis - giris).days ; toplam = gece × fiyat
6. yeni no üret, Rezervasyon nesnesi oluştur, listeye ekle
7. _kaydet()
8. Rezervasyon nesnesini döndür (UI numarayı gösterir)
```
**Not:** UI'da arama yapılmış olsa bile 2-4'ü tekrar kontrol edin. Arada başka biri aynı odayı
almış veya kullanıcı form alanını değiştirmiş olabilir. Hoca bunu sorabilir.

### 5.5 Doluluk
`tarihte_konakliyor_mu`: `giris ≤ tarih < cikis`. 20 odadan 15'i doluysa 15/20×100 = %75.

---

## 6. Arayüz (Tkinter) tasarımı

### 6.1 Ekran akışı
```
                ┌──────────────┐
                │   AnaEkran   │
                └──┬────────┬──┘
       "Müşteri"   │        │  "Yönetici"
                   ▼        ▼
        ┌──────────────┐  ┌──────────────┐  yanlış → messagebox hata
        │MusteriPaneli │  │  AdminGiris  │──┐
        └──────┬───────┘  └──────┬───────┘◄─┘
     "Ana Sayfa"│          doğru │
                ▼                ▼
            AnaEkran      ┌───────────────────────────┐
                          │ AdminPaneli               │
                          │ ┌────────┬──────────────┐ │
                          │ │ Özet   │              │ │
                          │ │ Odalar │   İçerik     │ │
                          │ │ Rezerv.│   Frame'i    │ │
                          │ │ Müşteri│              │ │
                          │ │Doluluk │              │ │
                          │ │ Gelir  │              │ │
                          │ │ Çıkış ─┼─► AnaEkran   │ │
                          │ └────────┴──────────────┘ │
                          └───────────────────────────┘
```

### 6.2 App sınıfı (sayfa yöneticisi)
- `App(tk.Tk)`: pencere, `self.otel`, `self.istatistik`, `self.yetki` nesnelerini **bir kez** oluşturur.
- Tek bir konteyner Frame; içine sayfalar yerleştirilir.
- `goster(sayfa_adi)`: ilgili Frame'i öne getirir (`tkraise`) **ve** o sayfanın `yenile()` metodunu çağırır.
- Her sayfa sınıfı `tk.Frame`'den türer (**kalıtım**), `__init__(self, ebeveyn, app)` alır ve `app.otel`'e erişir.
- Admin paneline erişim: `AdminPaneli` sadece `AdminGiris` başarılı olunca gösterilir; `app.admin_girisli` bayrağı tutun, `goster("admin")` çağrısında kontrol edin (yetki ayrımı puanı).

Ortak taban sınıf önerisi: `Sayfa(tk.Frame)` → `yenile()` boş metodu. Tüm sayfalar ondan türer.
Bu, sunumda "polimorfizm" örneği olarak anlatılabilir: App hangi sayfa olduğunu bilmeden `yenile()` çağırır.

### 6.3 ui/ortak.py
- **Tablo** sınıfı: `ttk.Treeview` + dikey `Scrollbar`'ı bir Frame içinde paketler.
  Metotlar: `doldur(satirlar)`, `temizle()`, `secili_satir()`. Altı ekran bunu kullanacak → kod tekrarı yok.
- `form_alani(ebeveyn, etiket, satir)` → Label+Entry oluşturup Entry döner.
- `stil_ayarla()` → `ttk.Style` ile müşteri (açık renk) ve admin (koyu yan menü) temaları. Yönerge "görsel olarak ayrı" istiyor.
- **Tuzak:** `Treeview.item(id)["values"]` sayıları int'e çevirir, "0532..." telefonun baştaki 0'ını yiyebilir. Seçili satırın kimliğini `iid` olarak (rezervasyon no / oda no) verin ve `selection()` ile iid'yi alın.

### 6.4 Müşteri Paneli (`ttk.Notebook` ile 3 sekme)
| Sekme | Bileşenler | Çağırdığı servis |
|---|---|---|
| **Odalar** | Tablo (No, Tip, Kapasite, Gecelik Fiyat), tip Combobox filtresi | `otel.odalari_getir(tip)` |
| **Oda Ara & Rezervasyon** | Giriş/Çıkış Entry (GG.AA.YYYY), kişi Spinbox → "Ara" → sonuç Tablosu → satır seç → Ad/Soyad/Telefon → "Devam" → `askyesno` ile özet (oda, tarihler, gece, gecelik, toplam) → onay → rezervasyon no'yu göster | `uygun_odalari_bul`, `rezervasyon_onizle`, `rezervasyon_olustur` |
| **Sorgula / İptal** | Rez. no Entry → "Sorgula" → bilgi Label'ları (no, müşteri, oda, tarihler, gece, ücret, durum) → "İptal Et" (askyesno) | `rezervasyon_bul`, `rezervasyon_iptal` |
| Üstte | "Ana Sayfaya Dön" butonu | `app.goster("ana")` |

Tarih girişi için harici `tkcalendar` **kullanmayın** (başka bilgisayarda kurulu olmayabilir). Entry + `dogrulama.tarih_coz` yeterli. İsterseniz gün/ay/yıl için 3 Combobox.

### 6.5 Admin Paneli sayfaları
| Sayfa | İçerik |
|---|---|
| **Özet** | Tarih seçici + kartlar (toplam oda, dolu, boş, doluluk %, aktif rez, müşteri, gelir) |
| **Oda Yönetimi** | Tablo + sağda form (no, tip Combobox, kapasite, fiyat) + Ekle / Güncelle / Sil. Satıra tıklayınca form dolsun (`<<TreeviewSelect>>` olayı) |
| **Rezervasyon Yönetimi** | Arama kutusu + Tablo (no, müşteri, oda, giriş, çıkış, kişi, ücret, durum) + Detay / Güncelle (Toplevel form) / İptal |
| **Müşteriler** | Arama kutusu + Tablo (ad, soyad, telefon, rez no, oda, tarihler) |
| **Doluluk** | Tarih seç → dolu odalar tablosu, boş odalar tablosu, oteldeki müşteriler, oran (`ttk.Progressbar` ile görsel) |
| **Gelir & İstatistik** | Toplam/aktif/iptal sayısı, toplam gelir, bonus istatistikler, bonus Matplotlib grafiği (`FigureCanvasTkAgg`) |
| **Çıkış** | bayrağı sıfırla → ana ekran |

---

## 7. Ekip görev dağılımı (3 kişi)

Katmana göre bölüyoruz; çünkü katmanlar arasındaki **sözleşme** (metot isimleri, Bölüm 4) baştan
belli olursa herkes aynı anda çalışabilir.

### 👤 Kişi 1 — Çekirdek / Backend ("Algoritmacı")
**Dosyalar:** `models/*`, `core/hatalar.py`, `core/dogrulama.py`, `core/veri_deposu.py`, `core/otel.py`, `tests/test_algoritma.py`
**Sonra (dengelemek için):** `ui/admin/rezervasyon_yonetimi.py` (kendi yazdığı güncelleme algoritmasını kullanan ekran)
**Öğrenecekleri:** sınıflar, classmethod/staticmethod, datetime, json, dosya I/O, exception, liste/sözlük algoritmaları
**Rapor bölümleri:** Veri yapıları, dosya yapısı, **tarih/oda uygunluğu algoritması**, akış şemaları: *uygun oda arama, rezervasyon oluşturma, tarih çakışması kontrolü*
**Puan etkisi:** ~40 puanlık kısmı (algoritma 15 + dosya 10 + OOP'nin çekirdeği + hata) taşıyor. İlk teslim tarihi diğerlerinden önce olmalı.

### 👤 Kişi 2 — Uygulama iskeleti + Müşteri tarafı
**Dosyalar:** `main.py`, `config.py`, `ui/app.py`, `ui/ortak.py`, `ui/ana_ekran.py`, `ui/musteri_paneli.py`
**Öğrenecekleri:** Tkinter temeli, Frame geçişleri, Notebook, Treeview, Entry/Combobox/Spinbox, messagebox, olay (event) bağlama, kalıtım
**Rapor bölümleri:** Genel program akışı şeması, *rezervasyon iptal* akış şeması, GUI bölümü (müşteri ekran görüntüleri + açıklamalar), müşteri test senaryoları
**Ek sorumluluk:** Sunum dosyasının iskeleti.
**Not:** `ortak.py` (Tablo bileşeni) erken bitmeli; Kişi 3 de onu kullanacak.

### 👤 Kişi 3 — Yönetici tarafı + İstatistik
**Dosyalar:** `core/yetki.py`, `core/istatistik.py`, `ui/admin_giris.py`, `ui/admin/admin_paneli.py`, `ozet_sayfasi.py`, `oda_yonetimi.py`, `musteri_listesi.py`, `doluluk_sayfasi.py`, `istatistik_sayfasi.py`
**Öğrenecekleri:** yetkilendirme, hashlib (bonus), sözlükle gruplama/sayma, Treeview CRUD ekranları, ttk.Style, (bonus) Matplotlib
**Rapor bölümleri:** *Yönetici giriş kontrolü* akış şeması, admin ekran görüntüleri, doluluk/gelir hesaplama açıklaması, admin test senaryoları
**Bonus sahibi:** Matplotlib grafikleri, aylık gelir raporu.

### 👥 Ortak işler
- Gün 1 toplantısı (Bölüm 9'daki "sözleşme").
- Rapor: Giriş/amaç, teknolojiler, gereksinim analizi, sonuç & değerlendirme → birlikte.
- **Çapraz kod inceleme** (kod hâkimiyeti 10P, herkese ayrı soru gelebilir):
  Kişi 1 → Kişi 2'nin kodunu, Kişi 2 → Kişi 3'ün, Kişi 3 → Kişi 1'in kodunu okuyup **sesli anlatır**.
  Özellikle **tarih çakışması algoritmasını herkes** tahtada anlatabilmeli.

### Bağımlılık ve "stub" tekniği
Kişi 2 ve 3, Kişi 1'in `Otel` sınıfı bitmeden çalışmaya başlamak için geçici bir **sahte sınıf**
yazabilir: aynı metot isimleri, gövdesinde elle yazılmış birkaç örnek oda/rezervasyon listesi döner.
Gerçek `Otel` gelince sadece import satırı değişir. (Bu, arayüz-sözleşme mantığının güzel bir
gösterimidir; raporda bahsedebilirsiniz.)

---

## 8. Zaman planı (bugün 3 Aralık, sunumlar 14 Aralık'tan itibaren)

| Tarih | Kişi 1 | Kişi 2 | Kişi 3 |
|---|---|---|---|
| **3–4 Ara** (birlikte) | Klasör yapısı, git deposu, JSON şeması, metot isimleri sözleşmesi, `config.py`, örnek 20 oda | ← | ← |
| **5–6 Ara** | models + hatalar + dogrulama + veri_deposu | app.py frame geçişi + ana ekran + ortak.Tablo | yetki.py + admin giriş + admin panel iskeleti (sol menü) |
| **7–8 Ara** | otel.py: algoritmalar + rezervasyon işlemleri + konsol testleri | Müşteri paneli 3 sekme (stub ile) | Oda yönetimi + istatistik.py |
| **9–10 Ara** | Rezervasyon yönetimi ekranı | Gerçek Otel'e bağlama, hata mesajları | Özet, doluluk, müşteri listesi, gelir sayfaları |
| **11 Ara** (birlikte) | **Entegrasyon günü** — tüm senaryoları uçtan uca dene, bug listesi | ← | ← |
| **12 Ara** | Bonuslar (indirim, hafta sonu fiyatı) | Ekran görüntüleri + sunum | Matplotlib grafikleri |
| **13 Ara** | Rapor + akış şemaları + çapraz kod anlatımı provası | ← | ← |

Akış şemaları için: draw.io (diagrams.net) ücretsiz ve yeterli.

---

## 9. Gün 1'de karar verilecekler (sözleşme)

1. Tarih **giriş formatı** (ekranda): `GG.AA.YYYY` — **saklama formatı**: `YYYY-AA-GG`
2. Oda tipleri listesi → `config.ODA_TIPLERI`
3. Durum değerleri: `"Aktif"`, `"İptal"` (Türkçe karakterli string, her yerde aynı yazılmalı → `config`'de sabit)
4. Rezervasyon no formatı: `RZ-0001`
5. `Otel` metot isimleri ve parametre sırası (Bölüm 4.5 tablosu) — değiştirmek isteyen grupla konuşur
6. Hatalar: core **exception fırlatır**, UI **yakalar**. Core'da `print` / `messagebox` yok.
7. Kod stili: değişken/fonksiyon `snake_case`, sınıf `PascalCase`, Türkçe isim ama dosya adlarında Türkçe karakter yok.
8. Git: herkes kendi dalında (`kisi1-core`, `kisi2-musteri`, `kisi3-admin`), `main`'e birleştirmeden önce bir başkası okur.

---

## 10. Hocanın soracağı / bozacağı noktalar (test listesi)

| # | Senaryo | Beklenen |
|---|---|---|
| 1 | Kişi sayısına "abc" yaz | Hata mesajı, çökme yok |
| 2 | Kişi = 0 veya -2 | Hata mesajı |
| 3 | Tarih "31.02.2026" veya "2026/11/10" | "Geçersiz tarih" |
| 4 | Çıkış = giriş veya çıkış < giriş | Hata |
| 5 | 10–15 doluyken 12–17 | Oda listede görünmez / oluşturma reddedilir |
| 6 | 10–15 doluyken 15–18 | **İzin verilir** |
| 7 | Rezervasyonu iptal et, aynı tarihe tekrar ara | Oda tekrar görünür |
| 8 | Kapasite 2 odaya 3 kişi | Reddedilir |
| 9 | Olmayan rez no "RZ-9999" sorgula | "Bulunamadı" |
| 10 | Aynı oda no ile ikinci oda ekle | Reddedilir |
| 11 | Aktif rezervasyonu olan odayı sil | Uyarı, silinmez |
| 12 | Admin yanlış şifre | Panel açılmaz, hata |
| 13 | Oda fiyatını değiştir, programı kapat-aç | Yeni fiyat duruyor (JSON'a yazılmış) |
| 14 | Rezervasyonun tarihini başka rezervasyonla çakışacak şekilde güncelle | Reddedilir; kendi tarihini 1 gün uzatmak ise **kabul** edilir (haric_rez_no) |
| 15 | İptal edilen rezervasyon | Gelire dahil değil |
| 16 | `odalar.json`'u sil / boz, programı aç | Çökmez, varsayılanla açılır |
| 17 | Admin panelinden çıkış → geri tuşu yok, tekrar şifre ister | Yetki ayrımı |

Bu tablo aynen raporun **Test** bölümü olur (beklenen / gerçekleşen sütunu ekleyin).

---

## 11. Rapor iskeleti (yönergedeki zorunlu başlıklar)

1. Giriş — amaç, kapsam, problem, kullanıcı rolleri
2. Kullanılan teknolojiler — Python, Tkinter (ttk), json, datetime, hashlib, (Matplotlib)
3. Gereksinim analizi — Müşteri işlemleri / Yönetici işlemleri (tablo: gereksinim → karşılayan sınıf/metot)
4. **Akış şemaları** — genel akış, uygun oda arama, rezervasyon oluşturma, tarih çakışması, iptal, admin giriş
5. Yazılım tasarımı ve kod organizasyonu — Bölüm 1-2 diyagramları, sınıf diyagramı, veri yapıları ve neden seçildi
6. Tarih ve oda uygunluğu algoritması — Bölüm 5 (kendi cümlelerinizle + örnek tablo)
7. Dosya yapısı ve veri saklama — JSON örnekleri, ne zaman okunur/yazılır
8. Grafik arayüz — her ekranın görüntüsü + altına amaç/işlemler
9. Hata kontrolleri — her hata türü + ekran görüntüsü
10. Testler — Bölüm 10 tablosu
11. Sonuç ve değerlendirme — karşılaşılan problemler, çözümler, sınırlılıklar, gelecek geliştirmeler

Sınıf diyagramı (rapora konacak sade hali):
```
Oda ◄──── Rezervasyon ────► Musteri
 ▲             ▲
 └──── Otel ───┘ ◄─── IstatistikServisi
        │
        ▼
   VeriDeposu ──► JSON dosyaları

App(tk.Tk) ──► Sayfa(tk.Frame) ◄── AnaEkran, MusteriPaneli, AdminGiris, AdminPaneli, ...
```

---

## 12. Önerilen yazım sırası (öğrenme için)

1. `models/oda.py` → konsolda bir Oda oluştur, `to_dict` / `from_dict` ile gidip gel.
2. `veri_deposu.py` → odaları JSON'a yaz, oku, aynı mı kontrol et.
3. `otel.tarihler_cakisiyor_mu` → Bölüm 5.1 tablosunun 6 satırını konsoldan test et. **Hepsi geçmeden UI'ya geçme.**
4. `oda_musait_mi` → `uygun_odalari_bul` → `rezervasyon_olustur` (konsoldan).
5. `App` + boş ana ekran + iki boş panel arasında geçiş.
6. Tablo bileşeni → Odalar sekmesi (ilk "gerçek" ekran).
7. Kalan ekranlar.

Takıldığınız her adımda hangi dosyada, ne yapmaya çalıştığınızı ve aldığınız hatayı getirin;
cevabı vermeden yönlendiririm.
