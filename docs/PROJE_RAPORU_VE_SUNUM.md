# Mini Otel Rezervasyon Sistemi — Proje Raporu İskeleti ve Sunum Rehberi

> **Belge Amacı:** Bu doküman, `PROJE_PLANI.md` Bölüm 11'de tanımlanan **11 zorunlu rapor başlığını**, Erdem tarafından eksiksiz olarak yazılan rapor ve test bölümlerini, Selim ve Barış'ın kendi bölümlerini dakikalar içinde ekleyebileceği net yer tutucuları (**Bölüm A**) ve sunum + canlı demo rehberini (**Bölüm B**) tek dosyada birleştirir.
>
> **Ekip Dağılımı Referansı (`README.md`):**
> - **Selim (`selim-core`):** Rezervasyon motoru (`core/otel.py` algoritma & rezervasyon metotları), `test/test_algoritma.py`
> - **Barış (`kisi2-veri`):** Veri katmanı + oda işlemleri (`config.py`, `main.py`, `models/*`, `core/hatalar.py`, `core/dogrulama.py`, `core/veri_deposu.py`, `core/otel.py` oda metotları, `data/*.json`)
> - **Erdem (`kisi3-servis`):** Servisler + test + rapor birleştirme (`core/yetki.py`, `core/istatistik.py`, `test/test_servisler.py`, rapor & sunum)

---

# BÖLÜM A: PROJE RAPORU (11 BÖLÜM)

## 1. Giriş *(Ortak Bölüm — Taslak)*

### 1.1 Projenin Amacı ve Kapsamı
**Mini Otel Rezervasyon Sistemi**, küçük ve orta ölçekli bir otelin oda envanterini, müşteri rezervasyon süreçlerini, günlük doluluk takibini ve gelir istatistiklerini dijital ortamda hatasız yönetmek amacıyla Python programlama dili ve Nesne Yönelimli Programlama (OOP) ilkeleriyle geliştirilmiş bir masaüstü uygulamasıdır.

Sistem kapsamı iki temel modülden oluşur:
- **Çekirdek / Servis Katmanı (`models/`, `core/`):** Oda ve rezervasyon varlıklarını modeller, tarih çakışması ve kapasite kurallarını denetler, JSON tabanlı kalıcı depolamayı yönetir, yönetici kimlik doğrulamasını (SHA-256 + brute-force kilidi) ve dinamik doluluk/gelir istatistiklerini hesaplar.
- **Grafik Arayüz Katmanı (`ui/`):** Müşteri ve Yönetici ekranlarını görsel olarak birbirinden ayırarak kullanıcıdan girdi alır, iş mantığı servislerini çağırır ve özel hataları kullanıcı dostu uyarı mesajlarıyla gösterir.

### 1.2 Çözülen Problem
Geleneksel veya dosya/tablo bazlı manuel rezervasyon takibinde en sık karşılaşılan problemler şunlardır:
1. Aynı oda için çakışan tarihlerde çift rezervasyon yapılması,
2. Çıkış gününde odanın aynı gün yeni bir müşteriye verilebilmesi gerekirken hatalı tarih karşılaştırmalarıyla odanın boş yere kapalı gösterilmesi,
3. İptal edilen rezervasyonların toplam gelire dahil edilmesi veya iptal sonrası odanın tekrar satışa açılmaması,
4. Oda fiyatı güncellendiğinde geçmiş rezervasyon ücretlerinin geriye dönük bozulması,
5. Veri doğrulama eksiklikleri nedeniyle hatalı tarih/sayı girişlerinde programın çökmesi.

Bu proje, tüm iş kurallarını arayüzden tamamen bağımsız `core/` katmanında merkezileştirerek bu sorunları ortadan kaldırır.

### 1.3 Kullanıcı Rolleri
| Rol | Erişim Yetkisi | Temel İşlemler |
|---|---|---|
| **Müşteri** | Şifresiz (açık müşteri paneli) | Oda listesi ve tip filtreleme, tarih ve kişi sayısına göre uygun oda arama, ücret önizleme ve rezervasyon oluşturma, rezervasyon numarası (`RZ-XXXX`) ile sorgulama ve iptal etme |
| **Yönetici (Admin)** | Kullanıcı adı + SHA-256 şifre doğrulamalı panel | Günlük özet kartları, oda ekleme/güncelleme/silme (CRUD), rezervasyon arama/güncelleme/iptal, rezervasyonlardan türetilen müşteri listesi, günlük doluluk oranı ve gelir/istatistik analizi |

---

## 2. Kullanılan Teknolojiler *(Ortak Bölüm — Taslak)*

Proje, başka bilgisayarlarda harici paket kurulumu gerektirmeden (`pip install` bağımlılığı olmadan) doğrudan çalışabilmesi amacıyla **Python 3 standart kütüphanesi** üzerine inşa edilmiştir:

| Teknoloji / Modül | Kullanım Amacı | Projedeki Yeri |
|---|---|---|
| **Python 3** | Ana programlama dili, OOP sınıf yapısı, liste/sözlük/küme algoritmaları | Tüm proje |
| **Tkinter (`tkinter`, `ttk`)** | Masaüstü grafik kullanıcı arayüzü (`Frame`, `Notebook`, `Treeview`, `Scrollbar`, `Progressbar`, `messagebox`) | `ui/` katmanı |
| **`json`** | Oda, rezervasyon ve yönetici verilerinin kalıcı JSON dosyalarında saklanması (`ensure_ascii=False`, `indent=2`) | `core/veri_deposu.py`, `data/*.json` |
| **`datetime` (`date`, `datetime`)** | Ekran tarihlerinin (`GG.AA.YYYY`) ve dosya tarihlerinin (`YYYY-AA-GG`) güvenli `date` nesnelerine dönüştürülmesi ve gece/çakışma hesapları | `models/rezervasyon.py`, `core/dogrulama.py`, `core/otel.py`, `core/istatistik.py` |
| **`hashlib`** | Yönetici şifrelerinin düz metin yerine SHA-256 özeti (`hexdigest`) olarak saklanması ve doğrulanması | `core/yetki.py`, `core/veri_deposu.py`, `data/admin.json` |
| **`time` ve `math`** | 3 hatalı giriş sonrası 30 saniyelik kilit zaman damgası (`time.time()`) ve kalan sürenin yukarı yuvarlanması (`math.ceil`) | `core/yetki.py` |
| **`os`** | `config.py` içinde `__file__` üzerinden mutlak dosya yolu üretimi (farklı çalışma dizinlerinden başlatma desteği) | `config.py`, `core/veri_deposu.py` |
| **`matplotlib` *(Opsiyonel Bonus)*** | Yönetici gelir/istatistik ekranında görsel grafik çizimi (`FigureCanvasTkAgg`) | `ui/admin/istatistik_sayfasi.py` *(planlanan)* |

---

## 3. Gereksinim Analizi *(Ortak Bölüm — Taslak)*

Aşağıdaki tablo, proje yönergesindeki Müşteri ve Yönetici gereksinimlerinin kod tabanında hangi sınıf ve metotlar tarafından karşılandığını göstermektedir:

### 3.1 Müşteri İşlemleri Gereksinimleri
| # | Gereksinim | Karşılayan Sınıf / Modül | İlgili Metot / Fonksiyon |
|---|---|---|---|
| M1 | Tüm odaları ve oda tiplerine göre filtrelenmiş odaları listeleme | `Otel` (`core/otel.py`) | `odalari_getir(tip=None)` |
| M2 | Giriş/çıkış tarihi ve kişi sayısına göre uygun odaları arama ve fiyata göre sıralama | `Otel` + `dogrulama` | `tarih_coz()`, `pozitif_tamsayi()`, `uygun_odalari_bul(giris, cikis, kisi)` |
| M3 | İki rezervasyon aralığının `[giris, cikis)` yarı açık kuralına göre çakışmasını engelleme | `Otel` (`core/otel.py`) | `tarihler_cakisiyor_mu()`, `oda_musait_mi()` |
| M4 | Rezervasyon onayından önce gece sayısı ve toplam tutarı önizleme | `Otel` (`core/otel.py`) | `rezervasyon_onizle(oda_no, giris, cikis, kisi)`, `ucret_hesapla()` |
| M5 | Benzersiz `RZ-XXXX` numarasıyla rezervasyon oluşturma ve JSON'a kaydetme | `Otel` + `VeriDeposu` | `rezervasyon_olustur()`, `_yeni_rez_no()`, `_kaydet()` |
| M6 | Rezervasyon numarasıyla sorgulama yapma | `Otel` (`core/otel.py`) | `rezervasyon_bul(rez_no)` |
| M7 | Aktif rezervasyonu iptal etme ve odayı tekrar müsait hâle getirme | `Otel` + `Rezervasyon` | `rezervasyon_iptal(rez_no)`, `Rezervasyon.iptal_et()` |

### 3.2 Yönetici (Admin) İşlemleri Gereksinimleri
| # | Gereksinim | Karşılayan Sınıf / Modül | İlgili Metot / Fonksiyon |
|---|---|---|---|
| Y1 | Yönetici girişi doğrulama ve 3 yanlış denemede 30 sn kilitleme | `YetkiServisi` (`core/yetki.py`) | `giris_yap(kullanici, sifre)`, `kilitli_mi()`, `kalan_kilit_suresi()` |
| Y2 | Oda ekleme, güncelleme (aktif rezervasyon kapasite korumalı) ve silme | `Otel` (`core/otel.py`) | `oda_ekle()`, `oda_guncelle()`, `oda_sil()` |
| Y3 | Aktif rezervasyonu olan odanın silinmesini engelleme | `Otel` + `hatalar` | `oda_sil()` → `OdaSilinemezHatasi` |
| Y4 | Rezervasyon arama (no, ad soyad, telefon, oda no — Türkçe İ/I uyumlu) | `Otel` (`core/otel.py`) | `rezervasyon_ara(anahtar)`, `_kucult()` |
| Y5 | Rezervasyon güncelleme (kendi eski tarihiyle çakışmadan) | `Otel` (`core/otel.py`) | `rezervasyon_guncelle(rez_no, ..., haric_rez_no)` |
| Y6 | Rezervasyonlardan türetilen müşteri listesini görüntüleme | `Otel` (`core/otel.py`) | `musterileri_getir()` |
| Y7 | Seçilen tarihteki dolu/boş odalar, doluluk oranı (%) ve oteldeki müşteriler | `IstatistikServisi` (`core/istatistik.py`) | `dolu_odalar()`, `bos_odalar()`, `doluluk_orani()`, `oteldeki_musteriler()` |
| Y8 | Yönetici özet kartları, toplam gelir (iptaller hariç) ve grup analizleri | `IstatistikServisi` (`core/istatistik.py`) | `ozet()`, `toplam_gelir()`, `rez_sayilari()`, `toplam_musteri()`, `tipe_gore_gelir()`, `aylik_gelir()`, `en_populer_oda_tipi()`, `en_cok_rezerve_oda()` |
| Y9 | Eksik/bozuk JSON dosyasında çökmeden varsayılan verilerle açılma | `VeriDeposu` (`core/veri_deposu.py`) | `_json_oku()`, `odalari_yukle()`, `rezervasyonlari_yukle()`, `admin_bilgisi_yukle()` |

---

## 4. Akış Şemaları *(Selim + Erdem)*

> [!NOTE]
> 4.1–4.5 akış şemaları **Selim**, 4.6 Yönetici Giriş Kontrolü akış şeması **Erdem** tarafından hazırlanmıştır. Şemalar Mermaid ile yazılmıştır; GitHub'da doğrudan çizilir, Word/PDF raporu için `docs/akis_semalari/` klasöründeki görseller kullanılır.

### 4.1 Genel Program Akışı *(Selim)*

Program `main.py` ile başlar. Önce `VeriDeposu` JSON dosyalarını okur (dosya yoksa ya da bozuksa program çökmez, boş listeyle başlar), ardından `Otel`, `IstatistikServisi`, `YetkiServisi` ve `HesapServisi` nesneleri **bir kez** oluşturulup bütün ekranlara aynı nesneler verilir. Böylece bir ekranda yapılan değişiklik (ör. yeni rezervasyon) diğer ekranlarda da hemen görünür. Program açıldığında kullanıcıyı **Ana Giriş Ekranı** karşılar; buradan Müşteri Paneline veya Yönetici Girişine geçilir. Müşteri panelinden üstteki logoya tıklanarak, yönetici panelinden ise "Çıkış Yap" ile ana ekrana dönülür. Ekranlar arası geçiş yeni pencere açmadan, `App.goster(sayfa_adi)` ile ilgili `Frame`'in öne getirilmesiyle yapılır. Yönetici paneline giriş yapılmadan gidilmek istenirse `goster` isteği otomatik olarak Yönetici Giriş ekranına yönlendirir.

```mermaid
flowchart TD
    A(["Başla: python main.py"]) --> B["VeriDeposu: odalar, rezervasyonlar,<br/>admin, kullanıcılar ve yorumlar JSON'dan okunur"]
    B --> B1{"Dosya var ve<br/>okunabilir mi?"}
    B1 -- "Hayır" --> B2["Boş liste ile devam et<br/>(program çökmez)"]
    B1 -- "Evet" --> C
    B2 --> C["Otel, IstatistikServisi, YetkiServisi,<br/>HesapServisi nesneleri bir kez oluşturulur"]
    C --> D["App penceresi kurulur,<br/>Ana Giriş Ekranı gösterilir"]
    D --> D1{"Ana ekranda seçim"}
    D1 -- "Müşteri Rezervasyon Portalı" --> D2["Müşteri Paneli"]
    D1 -- "Yönetici Paneli Girişi" --> J
    D2 --> E{"Kullanıcı ne yapmak istiyor?"}

    E -- "Oda ara / görüntüle" --> F["Uygun Oda Arama (Şema 4.2)"]
    E -- "Rezervasyon yap" --> G{"Müşteri hesabıyla<br/>giriş yapılmış mı?"}
    G -- "Hayır" --> G1["Müşteri Giriş / Kayıt ekranı"]
    G1 --> G
    G -- "Evet" --> H["Rezervasyon Oluşturma (Şema 4.4)"]
    E -- "Rezervasyonlarım: sorgula / iptal" --> I["Rezervasyon İptali (Şema 4.5)"]
    E -- "Yönetici girişi" --> J{"admin_girisli?"}
    J -- "Hayır" --> K["Yönetici Giriş ekranı (Şema 4.6)"]
    K --> K1{"Kullanıcı adı ve<br/>şifre doğru mu?"}
    K1 -- "Hayır" --> K2["Hata mesajı gösterilir"] --> K
    K1 -- "Evet" --> L["admin_girisli = True"]
    J -- "Evet" --> M
    L --> M["Yönetici Paneli: Özet, Oda Yönetimi,<br/>Rezervasyon Yönetimi, Müşteriler,<br/>Doluluk, Gelir ve İstatistik"]
    M --> N["Çıkış Yap: admin_girisli = False"]
    N --> D
    E -- "Logoya tıkla<br/>(ana sayfaya dön)" --> D

    F --> E
    H --> E
    I --> E
    D1 -- "Pencereyi kapat" --> Z
    E -- "Pencereyi kapat" --> Z(["Bitiş: Veriler her işlemde<br/>zaten JSON'a kaydedilmiştir"])
```

### 4.2 Uygun Oda Arama Akış Şeması *(Selim)*

Müşteri giriş tarihi, çıkış tarihi ve kişi sayısını girer. Arayüz önce metni tarihe çevirir (`dogrulama.tarih_coz`), sonra `Otel.uygun_odalari_bul(giris, cikis, kisi)` çağrılır. Fonksiyon önce girdileri kontrol eder; ardından her odaya iki soru sorar: *"kapasitesi yetiyor mu?"* ve *"bu tarihlerde boş mu?"*. Kapasite kontrolü ucuz olduğu için önce yapılır; kapasitesi yetmeyen odanın rezervasyonlarına hiç bakılmaz. İki soruyu da geçen odalar fiyata göre ucuzdan pahalıya sıralanıp döndürülür.

```mermaid
flowchart TD
    A(["Başla: Oda Bul butonu"]) --> B[/"Giriş tarihi, çıkış tarihi,<br/>kişi sayısı girilir"/]
    B --> C{"Tarihler GG.AA.YYYY<br/>biçiminde geçerli mi?"}
    C -- "Hayır" --> X1["DogrulamaHatasi:<br/>'Geçersiz tarih'"] --> XE
    C -- "Evet" --> D{"cikis <= giris?"}
    D -- "Evet" --> X2["DogrulamaHatasi: 'Çıkış tarihi giriş<br/>tarihinden sonra olmalıdır.'"] --> XE
    D -- "Hayır" --> E{"giris < bugün?"}
    E -- "Evet" --> X3["DogrulamaHatasi: 'Giriş tarihi<br/>bugünden önce olamaz.'"] --> XE
    E -- "Hayır" --> F{"kişi pozitif bir<br/>tam sayı mı?"}
    F -- "Hayır" --> X4["DogrulamaHatasi: 'Kişi sayısı pozitif<br/>bir tam sayı olmalıdır.'"] --> XE
    F -- "Evet" --> G["uygunlar = [ ]"]
    G --> H{"Sırada kontrol edilecek<br/>oda var mı?"}
    H -- "Evet" --> I{"oda.kapasite < kisi?"}
    I -- "Evet (atla)" --> H
    I -- "Hayır" --> J{"oda_musait_mi(oda, giris, cikis)?<br/>(Şema 4.3)"}
    J -- "Hayır (atla)" --> H
    J -- "Evet" --> K["uygunlar.append(oda)"] --> H
    H -- "Hayır" --> L["uygunlar fiyata göre sıralanır<br/>(ucuzdan pahalıya)"]
    L --> M{"Liste boş mu?"}
    M -- "Evet" --> N["'Uygun Oda Bulunamadı'<br/>bilgisi gösterilir"] --> Z
    M -- "Hayır" --> O["Uygun odalar kat planında<br/>ve listede gösterilir"] --> Z
    XE["messagebox.showerror ile<br/>hata nedeni gösterilir"] --> Z(["Bitiş"])
```

### 4.3 Tarih Çakışması Kontrolü Akış Şeması *(Selim)*

Bir odanın belirli tarihlerde boş olup olmadığını `Otel.oda_musait_mi(oda_no, giris, cikis, haric_rez_no=None)` belirler. Fonksiyon bütün rezervasyonları tek tek dolaşır; iptal edilmiş olanları, başka odaya ait olanları ve (güncelleme sırasında) güncellenen rezervasyonun kendisini atlar. Kalan her rezervasyon için `tarihler_cakisiyor_mu` çağrılır; **bir tane bile** çakışma bulunursa döngü beklemeden `False` döndürür. Hiç çakışma yoksa oda müsaittir.

```mermaid
flowchart TD
    A(["Başla: oda_musait_mi(oda_no, giris, cikis, haric_rez_no)"]) --> B{"Sırada kontrol edilecek<br/>rezervasyon var mı?"}
    B -- "Hayır" --> T(["Bitiş: True döndür<br/>(oda müsait)"])
    B -- "Evet" --> C{"rez.aktif_mi()?"}
    C -- "Hayır: iptal edilmiş,<br/>odayı tutmaz" --> B
    C -- "Evet" --> D{"rez.oda_no == oda_no?"}
    D -- "Hayır: başka oda" --> B
    D -- "Evet" --> E{"rez.no == haric_rez_no?"}
    E -- "Evet: güncellenen<br/>rezervasyonun kendisi" --> B
    E -- "Hayır" --> F{"tarihler_cakisiyor_mu:<br/>rez.giris < cikis<br/>VE giris < rez.cikis ?"}
    F -- "Hayır" --> B
    F -- "Evet" --> Y(["Bitiş: False döndür<br/>(oda dolu)"])
```

**Örnek (10–15 Kasım rezervasyonu varken):**

| Yeni talep | `10 < cikis` | `giris < 15` | Sonuç |
|---|---|---|---|
| 12–17 Kasım | 10 < 17 ✔ | 12 < 15 ✔ | **Çakışır → oda dolu** |
| 15–17 Kasım | 10 < 17 ✔ | 15 < 15 ✘ | Çakışmaz → oda müsait (çıkış günü yeni giriş yapılabilir) |
| 05–10 Kasım | 10 < 10 ✘ | 5 < 15 ✔ | Çakışmaz → oda müsait |

### 4.4 Rezervasyon Oluşturma Akış Şeması *(Selim)*

Müşteri kat planından boş bir odaya tıklar ve "Rezervasyonu Tamamla" der. Rezervasyon müşteri hesabına bağlı olduğundan ad, soyad ve telefon hesap bilgilerinden alınır. Önce `rezervasyon_onizle` ile **kayıt yapmadan** bütün kontroller çalıştırılır ve müşteriye oda, tarihler, gece sayısı, gecelik fiyat ve toplam tutar gösterilir. Müşteri onaylarsa `hesap_ile_rezervasyon_olustur` hesap başına aktif rezervasyon sınırını (3) kontrol eder ve `rezervasyon_olustur`'u çağırır. Arama ekranında oda uygun görünmüş olsa bile kontroller burada **bir kez daha** yapılır; çünkü arama ile onay arasında başka biri aynı odayı almış olabilir.

```mermaid
flowchart TD
    A(["Başla: Rezervasyonu Tamamla"]) --> B{"Oda seçildi mi?"}
    B -- "Hayır" --> X0["'Lütfen önce kat planından<br/>müsait bir oda seçin' uyarısı"] --> Z
    B -- "Evet" --> C{"Müşteri hesabıyla<br/>giriş yapılmış mı?"}
    C -- "Hayır" --> C1["'Giriş yapmanız gerekiyor'<br/>Giriş / Kayıt ekranına yönlendir"] --> Z
    C -- "Evet" --> D["rezervasyon_onizle(oda, giris, cikis, kisi)<br/>(kayıt YAPMAZ, sadece kontrol eder)"]
    D --> D1{"Kontroller geçti mi?<br/>(tarih, oda var mı, kapasite, çakışma)"}
    D1 -- "Hayır" --> XE
    D1 -- "Evet" --> E[/"Onay penceresi: oda, tarihler, gece sayısı,<br/>gecelik fiyat, gece × fiyat = toplam"/]
    E --> F{"Müşteri onaylıyor mu?"}
    F -- "Hayır" --> Z
    F -- "Evet" --> G{"Hesabın aktif rezervasyon<br/>sayısı >= 3 mü?"}
    G -- "Evet" --> X1["SinirHatasi"] --> XE
    G -- "Hayır" --> H{"Ad, soyad, telefon dolu mu?<br/>Ad harf, telefon 10-11 rakam mı?"}
    H -- "Hayır" --> X2["DogrulamaHatasi"] --> XE
    H -- "Evet" --> I{"_girdi_kontrol: cikis > giris,<br/>giris >= bugün, kişi > 0 ?"}
    I -- "Hayır" --> X3["DogrulamaHatasi"] --> XE
    I -- "Evet" --> J{"oda_bul: oda sistemde var mı?"}
    J -- "Hayır" --> X4["BulunamadiHatasi"] --> XE
    J -- "Evet" --> K{"kisi > oda.kapasite?"}
    K -- "Evet" --> X5["KapasiteHatasi"] --> XE
    K -- "Hayır" --> L{"oda_musait_mi?<br/>(Şema 4.3)"}
    L -- "Hayır" --> X6["CakismaHatasi"] --> XE
    L -- "Evet" --> M["gece = (cikis - giris).days<br/>toplam = gece × oda.fiyat"]
    M --> N["_yeni_rez_no(): en büyük numara + 1<br/>(ör. RZ-0007)"]
    N --> O["Rezervasyon nesnesi oluşturulur,<br/>durum = Aktif, listeye eklenir"]
    O --> P["_kaydet(): odalar.json ve<br/>rezervasyonlar.json güncellenir"]
    P --> Q["'Rezervasyon oluşturuldu: RZ-0007'<br/>bilgi mesajı"] --> Z
    XE["messagebox.showerror ile<br/>hata nedeni gösterilir"] --> Z(["Bitiş"])
```

### 4.5 Rezervasyon İptal Akış Şeması *(Selim)*

Müşteri "Rezervasyonlarım" listesinden bir rezervasyon seçer. İptal butonu yalnızca rezervasyon aktifse ve çıkış tarihi henüz geçmemişse etkin olur. Müşteri onay verince `hesap_ile_rezervasyon_iptal` rezervasyonun gerçekten bu müşteriye ait olduğunu kontrol eder, ardından `rezervasyon_iptal` çağrılır. Kayıt **silinmez**; yalnızca durumu `İptal` yapılır. Böylece geçmiş korunur, `oda_musait_mi` iptal edilen kaydı atladığı için oda o tarihler için tekrar müsait olur ve gelir hesabı bu kaydı dışarıda bırakır. Yönetici panelindeki iptal de aynı `rezervasyon_iptal` fonksiyonunu kullanır (sahiplik kontrolü olmadan).

```mermaid
flowchart TD
    A(["Başla: Rezervasyonlarım"]) --> B[/"Listeden rezervasyon seçilir<br/>(RZ no ile detay gösterilir)"/]
    B --> C{"Durum Aktif VE<br/>çıkış tarihi > bugün?"}
    C -- "Hayır" --> C1["İptal butonu pasif kalır"] --> Z
    C -- "Evet" --> D["İptal Et butonuna basılır"]
    D --> E{"'Emin misiniz?'<br/>onayı verildi mi?"}
    E -- "Hayır" --> Z
    E -- "Evet" --> F{"Müşteri giriş yapmış mı?"}
    F -- "Hayır" --> X1["YetkiHatasi"] --> XE
    F -- "Evet" --> G{"rezervasyon_bul: RZ no<br/>sistemde var mı?"}
    G -- "Hayır" --> X2["BulunamadiHatasi"] --> XE
    G -- "Evet" --> H{"Rezervasyon bu müşterinin mi?<br/>(telefon eşleşiyor mu)"}
    H -- "Hayır" --> X3["YetkiHatasi: 'Bu rezervasyon size ait değil.'"] --> XE
    H -- "Evet" --> I{"rez.aktif_mi()?"}
    I -- "Hayır" --> X4["DogrulamaHatasi: 'zaten iptal edilmiş'"] --> XE
    I -- "Evet" --> J["rez.iptal_et(): durum = İptal<br/>(kayıt silinmez)"]
    J --> K["_kaydet(): rezervasyonlar.json güncellenir"]
    K --> L["Oda bu tarihlerde yeniden müsait olur<br/>(oda_musait_mi iptalleri atlar)"]
    L --> M["'RZ-xxxx iptal edildi' mesajı,<br/>liste yenilenir"] --> Z
    XE["messagebox.showerror ile<br/>hata nedeni gösterilir"] --> Z(["Bitiş"])
```

---

### 4.6 Yönetici Giriş Kontrolü Akış Şeması *(Erdem — Tamamlandı)*

Yönetici paneline yetkisiz erişimi ve kaba kuvvet (brute-force) şifre denemelerini engellemek için `core/yetki.py` içerisindeki `YetkiServisi` sınıfı iki aşamalı bir güvenlik akışı uygular:
1. **Kilit Kontrolü (`time.time()` ve `math.ceil`):** Ardışık `MAKS_HATALI_GIRIS = 3` hatalı deneme sonrasında sistem hesabı `KILIT_SURESI_SN = 30` saniye boyunca kilitler. Kilit süresi bitmeden doğru şifre girilse dahi `YetkiHatasi` fırlatılarak giriş reddedilir. Süre dolduğunda sayaç ve kilit zamanı otomatik sıfırlanır.
2. **Boş Alan Doğrulama ve SHA-256 Özet Karşılaştırması:** Kilit yoksa önce kullanıcı adı ve şifrenin metin (`str`) olduğu ve boş bırakılmadığı kontrol edilir (bu adımda `DogrulamaHatasi` fırlatılır ve hatalı giriş sayacı artırılmaz). Ardından girilen şifrenin `hashlib.sha256(sifre.encode("utf-8")).hexdigest()` özeti alınarak `data/admin.json` içindeki kayıtlı özetle karşılaştırılır. Başarılı girişte sayaç sıfırlanır ve `True` döndürülür.

#### Diyagram 1 — Mermaid Akış Şeması (Markdown / GitHub / PDF Araçları İçin)
```mermaid
flowchart TD
    A(["Başla: Yönetici Giriş Ekranı"]) --> B[/"Kullanıcı Adı ve Şifre Girilir"/]
    B --> C{"Hesap Kilitli mi?<br/>(simdi < kilit_bitis_zamani)"}
    C -- "Evet" --> D["Kalan Süreyi Hesapla<br/>kalan = max(1, ceil(kilit_bitis - simdi))"]
    D --> E["YetkiHatasi Fırlat:<br/>'Lütfen X saniye sonra tekrar deneyin'"]
    E --> Z(["Bitiş: Panel Açılmaz / Hata Gösterilir"])

    C -- "Hayır (Süre Dolmuşsa Sayacı Sıfırla)" --> F{"Tip str Değil mi veya<br/>Alanlar Boş mu?"}
    F -- "Evet" --> G["DogrulamaHatasi Fırlat:<br/>'Kullanıcı adı ve şifre boş bırakılamaz'<br/>(Hatalı sayaç artırılmaz)"]
    G --> Z

    F -- "Hayır" --> H["Girilen Şifrenin SHA-256 Özetini Al<br/>sha256(sifre.encode('utf-8')).hexdigest()"]
    H --> I{"kullanici.strip() == kayitli_kullanici<br/>VE girilen_ozet == kayitli_ozet?"}

    I -- "Evet" --> J["hatali_giris_sayisi = 0<br/>kilit_bitis_zamani = 0.0"]
    J --> K["True Döndür -> app.admin_girisli = True"]
    K --> L(["Bitiş: Yönetici Paneline Yönlendir"])

    I -- "Hayır" --> M["hatali_giris_sayisi += 1"]
    M --> N{"hatali_giris_sayisi >= 3?"}
    N -- "Evet" --> O["kilit_bitis_zamani = simdi + 30"]
    O --> P["YetkiHatasi Fırlat:<br/>'3 kez hatalı giriş... 30 saniye kilitlendi'"]
    P --> Z

    N -- "Hayır" --> Q["YetkiHatasi Fırlat:<br/>'Kullanıcı adı veya şifre hatalı.'"]
    Q --> Z
```

#### Diyagram 2 — ASCII / Metin Akış Şeması (Word / PDF Çıktısı Yedeği)
```text
                        [ BAŞLA: Yönetici Giriş Ekranı ]
                                       │
                                       ▼
                        / Kullanıcı Adı ve Şifre Gir /
                                       │
                                       ▼
                  < simdi < kilit_bitis_zamani (Kilitli mi?) >
                     ├── EVET ──► kalan = max(1, ceil(kilit_bitis - simdi))
                     │            ──► [YetkiHatasi: "Lütfen X saniye sonra tekrar deneyin"]
                     │            ──► ( BİTİŞ: Panel Açılmaz )
                     ▼
                   HAYIR (Süre dolduysa kilit_bitis ve sayaç sıfırlanır)
                     │
                     ▼
                  < Girdi tipi str değil mi veya alanlar boş mu? >
                     ├── EVET ──► [DogrulamaHatasi: "Boş bırakılamaz" (sayaç artmaz)]
                     │            ──► ( BİTİŞ: Panel Açılmaz )
                     ▼
                   HAYIR
                     │
                     ▼
                  [ girilen_ozet = sha256(sifre.encode("utf-8")).hexdigest() ]
                     │
                     ▼
                  < kullanici.strip() == kayitli_kullanici VE girilen_ozet == kayitli_ozet? >
                     ├── EVET ──► hatali_giris_sayisi = 0; kilit_bitis_zamani = 0.0
                     │            ──► True döndür -> app.admin_girisli = True
                     │            ──► ( BİTİŞ: Yönetici Paneline Geç )
                     ▼
                   HAYIR
                     │
                     ▼
                  [ hatali_giris_sayisi += 1 ]
                     │
                     ▼
                  < hatali_giris_sayisi >= 3? >
                     ├── EVET ──► kilit_bitis_zamani = simdi + 30
                     │            ──► [YetkiHatasi: "3 kez hatalı giriş, 30 sn kilitlendi"]
                     │            ──► ( BİTİŞ: Panel Açılmaz )
                     └── HAYIR ─► [YetkiHatasi: "Kullanıcı adı veya şifre hatalı."]
                                  ──► ( BİTİŞ: Panel Açılmaz )
```

---

## 5. Yazılım Tasarımı ve Kod Organizasyonu *(Barış — Taslak Özet + Eklenti Alanı)*

> [!NOTE]
> Bu bölüm Barış'ın sorumluluğundadır. Mevcut kod tabanındaki gerçek sınıf ve klasör yapısı aşağıda özetlenmiştir; Barış'ın sınıf diyagramı ve veri yapısı gerekçelendirme notları `[Barış Eklentisi]` alanlarına eklenecektir.

### 5.1 Katmanlı Mimari ve Bağımlılık Yönü (`ui → core → models`)
Proje, sorumlulukların ayrılması (Separation of Concerns) prensibine göre üç katmanlı olarak tasarlanmıştır:
- **`models/` (`Oda`, `Musteri`, `Rezervasyon`):** Veriyi temsil eden varlık sınıflarıdır. Sözlük dönüşümleri (`to_dict`, `from_dict`) ve temel nesne metotları (`aktif_mi`, `iptal_et`, `tarihte_konakliyor_mu`) burada yer alır.
- **`core/` (`Otel`, `IstatistikServisi`, `YetkiServisi`, `VeriDeposu`, `dogrulama`, `hatalar`):** Tüm iş mantığı, doğrulamalar, dosya okuma/yazma ve istatistik hesapları buradadır. Hiçbir `core/` modülü `tkinter` import etmez.
- **`ui/` (`App`, `AnaEkran`, `MusteriPaneli`, `AdminGiris`, `AdminPaneli` ve alt sayfalar):** Yalnızca arayüz bileşenlerini yönetir; `Otel`, `IstatistikServisi` ve `YetkiServisi` metotlarını çağırır ve `OtelHatasi` istisnalarını yakalayarak `messagebox` ile gösterir.

### 5.2 Mevcut Klasör ve Dosya Organizasyonu
```text
mini-otel-rezervasyon/
├── main.py                      # Uygulama başlangıç noktası
├── config.py                    # Sabitler: dosya yolları (__file__ tabanlı), formatlar, oda tipleri, durumlar
├── data/
│   ├── odalar.json              # 20 başlangıç odası
│   ├── rezervasyonlar.json      # Rezervasyon kayıtları (gömülü müşteri bilgisi ile)
│   └── admin.json               # Yönetici kullanıcı adı ve SHA-256 şifre özeti
├── models/
│   ├── oda.py                   # class Oda
│   ├── musteri.py               # class Musteri
│   └── rezervasyon.py           # class Rezervasyon
├── core/
│   ├── hatalar.py               # OtelHatasi ve 6 alt istisna sınıfı
│   ├── dogrulama.py             # Saf girdi doğrulama fonksiyonları
│   ├── veri_deposu.py           # class VeriDeposu (JSON I/O)
│   ├── otel.py                  # class Otel (oda & rezervasyon iş mantığı)
│   ├── istatistik.py            # class IstatistikServisi
│   └── yetki.py                 # class YetkiServisi
├── ui/                          # Tkinter ekranları (iskelet dosyalar)
│   ├── app.py, ortak.py, ana_ekran.py, musteri_paneli.py, admin_giris.py
│   └── admin/ (admin_paneli.py, ozet_sayfasi.py, oda_yonetimi.py, rezervasyon_yonetimi.py, musteri_listesi.py, doluluk_sayfasi.py, istatistik_sayfasi.py)
└── test/
    ├── test_algoritma.py        # 97 çekirdek algoritma ve rezervasyon testi
    ├── test_servisler.py        # 99 YetkiServisi, IstatistikServisi, dogrulama, VeriDeposu testi
    └── test_senaryolar.py       # 17 uçtan uca sistem senaryosu (PROJE_PLANI.md Bölüm 10)
```

### 5.3 Temel Sınıf İlişkileri Diyagramı
```text
Oda ◄──── Rezervasyon ────► Musteri
 ▲             ▲
 └──── Otel ───┘ ◄─── IstatistikServisi
        │
        ▼
   VeriDeposu ──► data/*.json

YetkiServisi ──► VeriDeposu ──► data/admin.json

App(tk.Tk) ──► Sayfa(tk.Frame) ◄── AnaEkran, MusteriPaneli, AdminGiris, AdminPaneli, ...
```

`[Barış Eklentisi: Detaylı UML Sınıf Diyagramı (özellikler, metot imzaları, @classmethod/@staticmethod/@property kullanımları) ve Liste / Sözlük / Küme veri yapılarının tercih nedenleri buraya eklenecek.]`

---

## 6. Tarih ve Oda Uygunluğu, Doluluk ve Gelir Algoritmaları *(Selim + Erdem)*

### 6.1 Tarih Çakışması ve Oda Uygunluğu Algoritması *(Selim)*
`core/otel.py` içindeki rezervasyon motoru, her rezervasyonu **`[giris, cikis)` yarı açık aralığı** olarak modeller; giriş günü konaklamaya dahildir, çıkış günü ise oda boşaldığı için hariç tutulur.

İki rezervasyon aralığının çakışma koşulu (`Otel.tarihler_cakisiyor_mu`):
$$\text{Çakışma} \iff (g_1 < c_2) \land (g_2 < c_1)$$

| Mevcut Rezervasyon | Yeni Talep | Beklenen Sonuç | Açıklama |
|---|---|---|---|
| 10–15 Kasım | 12–17 Kasım | **Çakışır (`True`)** | Kısmen üst üste biniyor |
| 10–15 Kasım | 15–18 Kasım | **Çakışmaz (`False`)** | Çıkış günü yeni giriş yapılabilir (`15 < 15` yanlıştır) |
| 10–15 Kasım | 05–10 Kasım | **Çakışmaz (`False`)** | Giriş günü çıkış yapılabilir (`10 < 10` yanlıştır) |
| 10–15 Kasım | 08–20 Kasım | **Çakışır (`True`)** | Yeni talep mevcut rezervasyonu kapsıyor |
| 10–15 Kasım | 11–13 Kasım | **Çakışır (`True`)** | Yeni talep mevcut rezervasyonun içinde |
| 10–15 Kasım (`İptal`) | 12–17 Kasım | **Müsait** | `oda_musait_mi` iptal edilmiş kayıtları atlar |

Diğer çekirdek kurallar (`core/otel.py`):
- **`oda_musait_mi(oda_no, giris, cikis, haric_rez_no=None)`:** İptal edilmiş rezervasyonları ve başka odaları atlar; güncelleme işleminde kendi eski tarihleriyle çakışmaması için `haric_rez_no` parametresini yok sayar.
- **`uygun_odalari_bul(giris, cikis, kisi)`:** Önce `_girdi_kontrol` ile tarih/kişi doğrulaması yapar, kapasitesi yetmeyen ve dolu odaları eler, uygun odaları `oda.fiyat` değerine göre ucuzdan pahalıya sıralar.
- **`rezervasyon_olustur(...)`:** Arayüzde arama yapılmış olsa bile `_rezervasyon_kontrol` ile oda varlığı (`BulunamadiHatasi`), kapasite (`KapasiteHatasi`) ve çakışma (`CakismaHatasi`) kontrollerini sunucu/core tarafında tekrar uygular.
- **`_yeni_rez_no()`:** `len(rezervasyonlar) + 1` yerine mevcut numaralardaki en büyük sayıyı bulup `+ 1` ekleyerek (`RZ-0001` formatında) silme veya bozuk kayıt durumlarında numara çakışmasını önler.

#### 6.1.1 Çakışma formülü nasıl bulundu? (Tersinden düşünme ve De Morgan)

İki rezervasyonun ne zaman çakıştığını doğrudan yazmak zordur; çünkü kısmi binme, biri diğerinin içinde olma, biri diğerini kapsama gibi birçok durum vardır. Bunun yerine **ne zaman çakışmadığını** düşündük. İki aralık yalnızca iki durumda çakışmaz:

1. Birinci rezervasyon, ikincisi başlamadan **bitmiştir**: `cikis1 <= giris2`
2. İkinci rezervasyon, birincisi başlamadan **bitmiştir**: `cikis2 <= giris1`

Yani: `Çakışmıyor = (cikis1 <= giris2) VEYA (cikis2 <= giris1)`

Çakışma bunun tersidir. De Morgan kuralına göre `DEĞİL (A VEYA B) = (DEĞİL A) VE (DEĞİL B)` olduğundan:

`Çakışıyor = DEĞİL(cikis1 <= giris2) VE DEĞİL(cikis2 <= giris1)`
`Çakışıyor = (giris2 < cikis1) VE (giris1 < cikis2)`

Koddaki tek satır tam olarak budur: `return giris1 < cikis2 and giris2 < cikis1`. Bu formül yukarıdaki tablodaki beş durumun hepsini tek bir koşulla doğru sonuçlandırır; her durum için ayrı `if` yazmaya gerek kalmaz.

**Neden `<` kullanıldı, `<=` değil?** Çıkış günü oda boşalır. 10–15 Kasım rezervasyonu varken 15–17 Kasım talebinde `15 < 15` yanlış olduğu için çakışma çıkmaz ve yönergedeki *"ilk müşterinin çıkış yaptığı tarihten itibaren oda yeni rezervasyonlar için kullanılabilir olmalıdır"* kuralı sağlanır. `<=` kullansaydık aynı gün çıkış-giriş yapılamazdı.

#### 6.1.2 Uygun oda arama adımları (`uygun_odalari_bul`)

1. **Girdiler kontrol edilir** (`_girdi_kontrol`): çıkış girişten sonra mı, giriş bugünden önce değil mi, kişi sayısı pozitif bir tam sayı mı. Bu kontrol olmasaydı, örneğin ters tarihler girildiğinde hiçbir rezervasyonla çakışma bulunmaz ve bütün odalar "uygun" görünürdü.
2. Boş bir `uygunlar` listesi açılır ve otelin bütün odaları tek tek dolaşılır.
3. **Kapasite kontrolü önce yapılır:** `oda.kapasite < kisi` ise oda hemen atlanır. Bu kontrol tek bir karşılaştırmadır; kapasitesi yetmeyen oda için rezervasyon listesini taramaya gerek kalmaz.
4. **Tarih kontrolü:** `oda_musait_mi` o odanın aktif rezervasyonlarından herhangi biriyle çakışma var mı diye bakar (Şema 4.3).
5. İki kontrolü de geçen oda listeye eklenir; liste sonunda `sort(key=lambda oda: oda.fiyat)` ile ucuzdan pahalıya sıralanır.

Böylece yönergenin istediği gibi oda yalnızca "genel olarak dolu/boş" diye değil, **seçilen tarih aralığına göre** değerlendirilir. Odalar `n`, rezervasyonlar `r` adet ise en kötü durumda `n × r` karşılaştırma yapılır; 20 oda ve yüzlerce rezervasyon için bu anında sonuç verir.

#### 6.1.3 Kapasite kontrolü

Kapasite iki yerde kontrol edilir: aramada (`oda.kapasite < kisi` olan oda listelenmez) ve rezervasyon oluşturulurken (`_rezervasyon_kontrol` içinde `kisi > oda.kapasite` ise `KapasiteHatasi`). İkinci kontrol gereklidir, çünkü yönetici panelinden ya da başka bir yoldan arama yapılmadan rezervasyon oluşturulmak istenebilir. Motor arayüze güvenmez; her kural motorun içinde de vardır.

#### 6.1.4 Konaklama süresi ve ücret hesabı

- `gece_sayisi(giris, cikis) = (cikis - giris).days`. İki `date` nesnesinin farkı bir `timedelta` verir; `.days` gün sayısını döndürür. Kullanıcıdan gece sayısı ayrıca istenmez.
- `ucret_hesapla(oda, giris, cikis)`: `toplam = gece × oda.fiyat`.
- **Örnek:** Oda 201 (Çift Kişilik, 2.700 ₺/gece), 10.03.2027 → 13.03.2027: `gece = 3`, `toplam = 3 × 2.700 = 8.100 ₺`.
- Hesaplanan `gece` ve `toplam` rezervasyon kaydına **o anki fiyatla** yazılır. Yönetici daha sonra odanın fiyatını değiştirse bile eski rezervasyonların tutarı değişmez; müşteri onayladığı fiyatı öder.

#### 6.1.5 Rezervasyon güncelleme adımları (`rezervasyon_guncelle`)

Yönetici bir rezervasyonun odasını, tarihlerini veya kişi sayısını değiştirdiğinde:

1. Rezervasyon numarayla bulunur; yoksa `BulunamadiHatasi`, iptal edilmişse `DogrulamaHatasi` verilir.
2. Yeni değerler, yeni rezervasyon oluştururken kullanılan **aynı** `_rezervasyon_kontrol` fonksiyonundan geçer: tarih, oda var mı, kapasite, çakışma.
3. **`haric_rez_no` parametresi:** Çakışma kontrolünde güncellenen rezervasyonun kendisi atlanır. Bu olmasaydı, örneğin 10–15 Kasım rezervasyonunu 10–14 Kasım'a kısaltmak isteyen yönetici, rezervasyonun kendi eski tarihleriyle "çakışıyor" hatası alırdı.
4. Gece sayısı ve toplam ücret yeni değerlere göre yeniden hesaplanır, kayıt güncellenir ve `_kaydet()` ile dosyaya yazılır.

Yönetici eski kayıtları düzeltebilsin diye güncellemede geçmiş tarihe izin verilir (`gecmise_izin=True`); yeni rezervasyonda ise geçmiş tarih kabul edilmez.

#### 6.1.6 Rezervasyon numarası (`_yeni_rez_no`)

Numara `len(rezervasyonlar) + 1` ile değil, mevcut numaraların **en büyüğü + 1** ile üretilir. Kayıt sayısı ile numara her zaman aynı olmayabilir; örneğin dosyadan bir kayıt elle silinirse `len + 1` daha önce verilmiş bir numarayı tekrar üretir. En büyük + 1 yöntemi numaraların her zaman benzersiz kalmasını sağlar. Biçim `RZ-0001`, `RZ-0002` şeklindedir (`config.REZ_NO_ONEKI`).

---

### 6.2 Doluluk ve Gelir Hesaplamasının Açıklaması *(Erdem — Tamamlandı)*

Yönetici özet, doluluk ve istatistik ekranlarında gösterilen **hiçbir değer kod içerisine sabit (hardcoded) yazılmamıştır**. `core/istatistik.py` içerisindeki `IstatistikServisi` sınıfı, kendisine verilen `Otel` nesnesinin bellekteki güncel `odalar` ve `rezervasyonlar` listelerini her çağrıda baştan tarayarak tüm metrikleri dinamik olarak hesaplar.

#### 6.2.1 Günlük Doluluk ve `[giris, cikis)` Yarı Açık Aralık Formülü
Seçilen bir $T$ tarihinde bir rezervasyonun odayı dolu gösterip göstermeyeceği `Rezervasyon.aktif_mi()` ve `Rezervasyon.tarihte_konakliyor_mu(T)` metotlarının birleşimiyle belirlenir:

$$\text{Konaklıyor}(T) \iff (\text{durum} = \text{"Aktif"}) \land (\text{giriş} \le T < \text{çıkış})$$

- **Çıkış günü neden hariçtir (`T < cikis`)?** Otel işletmeciliği kuralına göre müşteri çıkış günü odayı boşaltır ve aynı gün yeni bir müşterinin giriş yapmasına izin verilir. Örneğin `10.12.2026 – 15.12.2026` tarihli bir rezervasyon `10, 11, 12, 13 ve 14 Aralık` tarihlerinde odayı **dolu** gösterir; `15 Aralık` tarihinde ise oda **boş** kabul edilir.
- **İptal edilmiş rezervasyonlar:** `rez.aktif_mi()` kontrolü `False` döndürdüğü için durumu `"İptal"` olan kayıtlar `dolu_odalar(T)` ve `oteldeki_musteriler(T)` listelerine dahil edilmez; `bos_odalar(T)` içinde müsait olarak görünür.
- **Tarih doğrulama (`_tarih_dogrula`):** Python'da `datetime` sınıfı `date` sınıfının alt sınıfı olduğundan, gelen değer önce `isinstance(tarih, datetime)` ile yakalanıp `.date()`'e çevrilir; geçersiz türlerde (ör. `str`, `None`, `int`) `DogrulamaHatasi` fırlatılır.

#### 6.2.2 Doluluk Oranı ve Sıfıra Bölme (`ZeroDivisionError`) Koruması
Günlük doluluk oranı şu formülle hesaplanır:

$$\text{Doluluk Oranı (\%)} = \begin{cases} 0.0 & \text{eğer } N_{\text{toplam oda}} = 0 \\ \text{round}\left(\dfrac{N_{\text{dolu oda}}(T)}{N_{\text{toplam oda}}} \times 100,\; 1\right) & \text{eğer } N_{\text{toplam oda}} > 0 \end{cases}$$

- **Sayısal Doğrulama (20 Oda Örneği):** Otelde $N_{\text{toplam oda}} = 20$ oda varken seçilen tarihte $N_{\text{dolu oda}}(T) = 15$ oda doluysa:
  $$\text{round}\left(\frac{15}{20} \times 100,\; 1\right) = 75.0 \quad (\%75.0)$$
- **`ZeroDivisionError` Koruması:** Yönetici tüm odaları sildiğinde veya başlangıçta oda listesi boş olduğunda (`len(self.otel.odalar) == 0`), `doluluk_orani()` ve `ozet()` metotları bölme işlemine girmeden doğrudan `0.0` döndürür; böylece `ZeroDivisionError` oluşması kesin olarak engellenir.

#### 6.2.3 Aktif Rezervasyon Geliri, Dondurulmuş Ücret ve Müşteri Tekilleştirme
1. **Toplam Gelir (`toplam_gelir()`):** Yalnızca `rez.aktif_mi()` koşulunu sağlayan rezervasyonların `rez.toplam` değerleri toplanır. İptal edilen rezervasyonlar hem toplam gelire hem de grup gelirlerine **asla dahil edilmez**. Ayrıca her rezervasyonun `toplam` tutarı oluşturulduğu anda hesaplanıp kaydedildiği (dondurulduğu) için, sonradan yapılan oda fiyatı güncellemeleri geçmiş gelir istatistiklerini geriye dönük değiştirmez.
2. **Rezervasyon Sayıları (`rez_sayilari()`):** Tüm rezervasyonların `toplam`, `aktif` ve `iptal` (`toplam - aktif`) sayılarını sözlük olarak üretir.
3. **Tekil Müşteri Sayısı (`toplam_musteri()`):** Aynı müşteri farklı tarihlerde birden fazla rezervasyon yapmış olabilir. `IstatistikServisi`, telefon numaralarını küme (`set`) yapısında toplayarak tekilleştirir (`{rez.musteri.telefon.strip() ...}`); böylece aynı müşteri `ozet()` ekranında iki kez sayılmaz.

#### 6.2.4 Sözlük (`dict`) Gruplama İstatistikleri ve Silinmiş Oda Koruması
`IstatistikServisi` yönetici analiz sayfası için dört gruplama metriği üretir:
- **`tipe_gore_gelir()`:** Aktif rezervasyonların oda numaralarından `otel.oda_bul(rez.oda_no)` ile oda tipini bulur ve `gelirler[oda.tip] = gelirler.get(oda.tip, 0) + rez.toplam` şeklinde toplar.
- **`aylik_gelir()`:** Aktif rezervasyonların giriş tarihlerinden `rez.giris.strftime("%Y-%m")` (`"YYYY-AA"`) anahtarı üreterek gelirleri aylara göre gruplar ve `dict(sorted(aylik.items()))` ile kronolojik sıraya dizer.
- **`en_populer_oda_tipi()`:** Aktif rezervasyon sayısına göre en çok tercih edilen oda tipini döndürür (kayıt yoksa `None`).
- **`en_cok_rezerve_oda()`:** Aktif rezervasyon sayısına göre en çok rezerve edilen oda numarasını döndürür (kayıt yoksa `None`).

**Kritik Kenar Durum Koruması (Silinmiş Oda):** `Otel.oda_sil()`, yalnızca gelecekteki veya devam eden aktif rezervasyonu olan odaların silinmesini engeller; geçmiş tarihli rezervasyonu olan bir oda silinebilir. Bu durumda eski rezervasyon kaydındaki `rez.oda_no` artık `otel.odalar` listesinde bulunmaz. `IstatistikServisi` bu olasılığı öngörerek:
- `dolu_odalar(T)` metodunda dolu oda numaralarını kümede topladıktan sonra `self.otel.odalar` üzerinden filtreleme yapar (silinmiş odalar listede hata üretmez),
- `tipe_gore_gelir()`, `en_populer_oda_tipi()` ve `en_cok_rezerve_oda()` metotlarında `self.otel.oda_bul(rez.oda_no)` çağrısını `try ... except BulunamadiHatasi: continue` bloğuna alır; böylece uygulama hiçbir istatistik ekranında çökmez.

---

## 7. Dosya Yapısı ve Veri Saklama *(Barış — Taslak Özet + Eklenti Alanı)*

> [!NOTE]
> Bu bölüm Barış'ın sorumluluğundadır. Mevcut JSON şemaları ve `VeriDeposu` davranışları aşağıda özetlenmiştir; Barış'ın detaylı açıklamaları `[Barış Eklentisi]` alanına eklenecektir.

### 7.1 `config.py` ve Mutlak Dosya Yolları
Farklı bilgisayarlardan veya farklı çalışma dizinlerinden başlatıldığında dosya bulunamama hatasını önlemek için `config.py` içinde `os.path.dirname(os.path.abspath(__file__))` ile mutlak yollar üretilir:
- `ODALAR_DOSYASI` → `data/odalar.json`
- `REZERVASYONLAR_DOSYASI` → `data/rezervasyonlar.json`
- `ADMIN_DOSYASI` → `data/admin.json`

### 7.2 JSON Dosya Şemaları ve Tasarım Kararları
1. **`data/odalar.json` (20 Varsayılan Oda):**
   ```json
   [
     {"no": 101, "tip": "Tek Kişilik", "kapasite": 1, "fiyat": 1500},
     {"no": 201, "tip": "Çift Kişilik", "kapasite": 2, "fiyat": 2700},
     {"no": 301, "tip": "Aile Odası", "kapasite": 4, "fiyat": 5000},
     {"no": 401, "tip": "Suit", "kapasite": 3, "fiyat": 7000}
   ]
   ```
   *(Varsayılan kurulumda `101–105` Tek Kişilik, `201–207` Çift Kişilik, `301–305` Aile Odası, `401–403` Suit olmak üzere toplam 20 oda bulunur.)*

2. **`data/rezervasyonlar.json` (Gömülü Müşteri ve Dondurulmuş Ücret):**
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
   - **Neden ayrı `musteriler.json` yok?** Müşteri listesi `Otel.musterileri_getir()` ile rezervasyonlardan türetilir; böylece iki dosya arasında veri tekrarı ve tutarsızlık oluşmaz.
   - **Tarih formatı:** JSON'da `YYYY-AA-GG` (`config.DOSYA_TARIH_FORMATI`) saklanır; program içinde `datetime.date` nesnesine dönüştürülür.

3. **`data/admin.json` (SHA-256 Şifre Özeti):**
   ```json
   {
     "kullanici": "admin",
     "sifre": "03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4"
   }
   ```

### 7.3 Okuma / Yazma Zamanları ve Bozuk Dosya Dayanıklılığı (`VeriDeposu`)
- **Ne zaman okunur?** Program açılışında `Otel.__init__` ve `YetkiServisi.__init__` çağrıldığında.
- **Ne zaman yazılır?** `Otel._kaydet()` aracılığıyla oda ekleme/güncelleme/silme ve rezervasyon oluşturma/iptal/güncelleme işlemlerinin hemen ardından (`ensure_ascii=False, indent=2`).
- **Hata toleransı:** `VeriDeposu._json_oku()` metodu `FileNotFoundError`, `json.JSONDecodeError` ve `OSError` hatalarını yakalar; `odalar.json` yoksa/bozuksa 20 varsayılan odayı oluşturup kaydeder, `rezervasyonlar.json` bozuksa `[]`, `admin.json` bozuksa `VARSAYILAN_ADMIN` sözlüğünü döndürür.

`[Barış Eklentisi: VeriDeposu metotlarının detaylı açıklaması ve veri kalıcılığı notları buraya eklenecek.]`

---

## 8. Grafik Kullanıcı Arayüzü *(Ortak Bölüm — UI Entegrasyonu Sonrası)*

> [!IMPORTANT]
> **Mevcut Durum Notu:** Bu rapor hazırlandığı anda `ui/` klasöründeki arayüz dosyaları (`app.py`, `ortak.py`, `ana_ekran.py`, `musteri_paneli.py`, `admin_giris.py`, `admin/*.py`) henüz boş iskelet hâlindedir. Arayüz geliştirilip `core/` katmanına bağlandığında aşağıdaki her ekranın ekran görüntüsü alınıp ilgili yer tutucuya eklenecektir.

### 8.1 Ekran Akışı ve Sayfa Mimarisi (`PROJE_PLANI.md` Bölüm 6)
- **Ana Ekran (`AnaEkran`):** Müşteri Paneli ve Yönetici Girişi arasında seçim sağlar.
- **Müşteri Paneli (`MusteriPaneli` — `ttk.Notebook` ile 3 Sekme):**
  1. **Odalar Sekmesi:** Oda tablosu (`No`, `Tip`, `Kapasite`, `Gecelik Fiyat`) ve tip filtresi (`Combobox`).
  2. **Oda Ara & Rezervasyon Sekmesi:** `GG.AA.YYYY` giriş/çıkış alanları, kişi `Spinbox`, uygun oda tablosu, müşteri formu (`Ad`, `Soyad`, `Telefon`), önizleme onay penceresi ve üretilen `RZ-XXXX` numarası gösterimi.
  3. **Sorgula / İptal Sekmesi:** Rezervasyon numarasıyla sorgulama ve onaylı iptal işlemi.
- **Yönetici Giriş (`AdminGiris`) ve Yönetici Paneli (`AdminPaneli` — 6 Sayfa):**
  1. **Özet (`ozet_sayfasi.py`):** Seçilen tarihe göre temel metrik kartları.
  2. **Oda Yönetimi (`oda_yonetimi.py`):** Tablo + Ekle/Güncelle/Sil formu (`<<TreeviewSelect>>`).
  3. **Rezervasyon Yönetimi (`rezervasyon_yonetimi.py`):** Arama kutusu, tablo, Detay/Güncelle/İptal işlemleri.
  4. **Müşteriler (`musteri_listesi.py`):** Arama kutusu ve rezervasyonlardan türetilen müşteri tablosu.
  5. **Doluluk (`doluluk_sayfasi.py`):** Dolu/boş oda tabloları, oteldeki müşteriler ve `ttk.Progressbar` doluluk çubuğu.
  6. **Gelir & İstatistik (`istatistik_sayfasi.py`):** Toplam/aktif/iptal sayıları, toplam gelir, aylık/tip kırılımları ve (bonus) Matplotlib grafiği.

`[Ekran Görüntüsü Alanı 8.1: Ana Ekran ve Müşteri Paneli (3 Sekme) ekran görüntüleri + kısa açıklamalar]`

`[Ekran Görüntüsü Alanı 8.2: Yönetici Giriş Ekranı ve Yönetici Paneli (6 Sayfa) ekran görüntüleri + kısa açıklamalar]`

---

## 9. Hata Kontrolleri *(Barış — Taslak Özet + Eklenti Alanı)*

> [!NOTE]
> Bu bölüm Barış'ın sorumluluğundadır. `core/hatalar.py` istisna hiyerarşisi ve `core/dogrulama.py` fonksiyonları aşağıda özetlenmiştir; arayüz hata ekran görüntüleri ve ek açıklamalar `[Barış Eklentisi]` alanına eklenecektir.

### 9.1 Özel İstisna Hiyerarşisi (`core/hatalar.py`)
`core/` katmanı hiçbir zaman `print` veya `messagebox` kullanmaz; kural ihlalinde aşağıdaki özel istisna sınıflarından birini fırlatır:

```text
OtelHatasi (Exception)  ──► Tüm proje hatalarının ortak taban sınıfı
├── DogrulamaHatasi     ──► Yanlış format, boş alan, negatif/0 sayı, çıkış <= giriş, geçmiş tarih, aynı oda no
├── BulunamadiHatasi    ──► Olmayan oda numarası veya rezervasyon numarası ("RZ-9999")
├── KapasiteHatasi      ──► Kişi sayısı oda kapasitesini aşıyor / aktif rezervasyonun altına düşürme
├── CakismaHatasi       ──► Seçilen tarih aralığında oda başka aktif rezervasyonla dolu
├── OdaSilinemezHatasi  ──► Gelecek veya devam eden aktif rezervasyonu bulunan oda silinmek isteniyor
└── YetkiHatasi         ──► Yanlış yönetici bilgisi veya 3 hatalı denemede 30 sn hesap kilidi
```

UI katmanında tek bir `try: ... except OtelHatasi as e: messagebox.showerror("Hata", str(e))` bloğu ile tüm iş kuralları yakalanır; program hiçbir kullanıcı girdisinde çökmez.

### 9.2 Girdi Doğrulama Fonksiyonları (`core/dogrulama.py`)
| Fonksiyon | Görev | Fırlattığı Hata |
|---|---|---|
| `bos_olmayan(metin, alan_adi)` | Boşlukları temizler (`strip`), boş veya `str` değilse hata verir | `DogrulamaHatasi` |
| `tarih_coz(metin)` | `"GG.AA.YYYY"` metnini `datetime.date` nesnesine çevirir (`"31.02.2026"` veya `"2026/11/10"` reddedilir) | `DogrulamaHatasi` |
| `pozitif_tamsayi(metin, alan_adi)` | `bool`/`float`/`None`/harf/0/negatif değerleri reddeder, `int > 0` döndürür | `DogrulamaHatasi` |
| `pozitif_sayi(metin, alan_adi)` | Virgül/nokta destekli sonlu `float > 0` döndürür (`NaN`/`inf` reddedilir) | `DogrulamaHatasi` |
| `telefon_dogrula(metin)` | Yalnızca ASCII rakamlardan oluşan 10–11 haneli telefon numarasını doğrular | `DogrulamaHatasi` |
| `ad_dogrula(metin, alan_adi)` | Rakam içermediğini ve en az bir harf içerdiğini doğrular | `DogrulamaHatasi` |

`[Barış Eklentisi: Hata yakalama akışı açıklaması ve arayüzdeki messagebox.showerror ekran görüntüleri buraya eklenecek.]`

---

## 10. Testler *(Erdem — Tamamlandı)*

### 10.1 Otomatik Konsol Testleri ve Komutları
Çekirdek algoritma ve servis katmanı, arayüz (`ui/`) bağımlılığı olmadan konsoldan izole bellek ve geçici klasörler (`tempfile.TemporaryDirectory`) kullanılarak test edilmiştir:

| Komut | Kapsam | Sonuç |
|---|---|---|
| `python3 -m test.test_algoritma` | Tarih çakışması (6 senaryo), gece/ücret hesabı, `oda_musait_mi`, `uygun_odalari_bul`, `_yeni_rez_no`, `rezervasyon_olustur/onizle/iptal/guncelle/ara`, `musterileri_getir`, Türkçe `İ/I` ve kenar durumlar | **97 / 97 test geçti** |
| `python3 -m test.test_servisler` | `YetkiServisi` (SHA-256, 3 deneme 30 sn kilit, kilitliyken doğru şifre reddi, süre sonu sıfırlama, `admin.json` eksik/bozuk), `IstatistikServisi` (20 odada 15 dolu = %75.0, 0 odada `ZeroDivisionError` koruması, iptaller hariç gelir, silinmiş oda koruması), `dogrulama`, `VeriDeposu` entegrasyonu | **99 / 99 test geçti** |
| `python3 -m test.test_senaryolar` | `PROJE_PLANI.md` Bölüm 10'daki 17 uçtan uca senaryonun gerçek çekirdek ve dosya katmanı üzerinden doğrulanması | **17 / 17 senaryo geçti** |

**Toplam Doğrulanan Otomatik Test:** **213 / 213 geçti (`97 + 99 + 17`, `0` hata, `0` atlanan test)**. *(UI entegrasyonu tamamlandıktan sonra aynı 17 senaryo arayüz ekranları üzerinden de ayrıca doğrulanacaktır.)*

### 10.2 Sistem Doğrulama Tablosu (17 Senaryo — `PROJE_PLANI.md` Bölüm 10)

Aşağıdaki tablo yönergede ve `PROJE_PLANI.md` Bölüm 10'da yer alan 17 kritik senaryonun `python3 -m test.test_senaryolar` çalıştırmasından elde edilen beklenen ve gerçekleşen sonuçlarını içerir:

| # | Senaryo | Beklenen | Gerçekleşen | Geçti mi |
|---|---|---|---|---|
| **1** | Kişi sayısına `"abc"` yaz | `DogrulamaHatasi`, çökme yok | `DogrulamaHatasi: Kişi sayısı geçerli bir tam sayı olmalıdır.` | **GEÇTİ** *(UI bekliyor)* |
| **2** | Kişi = `0` veya `-2` | `DogrulamaHatasi` | `dogrulama` ve `Otel` `0`/`-2` için `DogrulamaHatasi` fırlattı | **GEÇTİ** *(UI bekliyor)* |
| **3** | Tarih `"31.02.2026"` veya `"2026/11/10"` | `"Geçersiz tarih"` (`DogrulamaHatasi`) | Her iki tarih reddedildi (`Geçersiz tarih: '31.02.2026'. ...` / `Geçersiz tarih: '2026/11/10'. ...`) | **GEÇTİ** *(UI bekliyor)* |
| **4** | Çıkış = giriş veya çıkış < giriş | `DogrulamaHatasi` | Arama ve oluşturma aynı/ters tarihleri reddetti | **GEÇTİ** *(UI bekliyor)* |
| **5** | `10–15` doluyken `12–17` | Oda listede görünmez, oluşturma `CakismaHatasi` verir | Oda `201` listede yok, oluşturma `CakismaHatasi` ile reddedildi | **GEÇTİ** *(UI bekliyor)* |
| **6** | `10–15` doluyken `15–18` | İzin verilir (çıkış günü giriş) | Oda `201` uygun göründü ve `RZ-0002` oluşturuldu | **GEÇTİ** *(UI bekliyor)* |
| **7** | Rezervasyonu iptal et, aynı tarihe ara | İptal başarılı, oda tekrar görünür | İptal sonrası oda `201` uygun listesinde tekrar göründü | **GEÇTİ** *(UI bekliyor)* |
| **8** | Kapasite `2` odaya `3` kişi | `KapasiteHatasi` ile reddedilir | `KapasiteHatasi: Oda 201 en fazla 2 kişiliktir (3 kişi girildi).` | **GEÇTİ** *(UI bekliyor)* |
| **9** | Olmayan rez no `"RZ-9999"` sorgula | `BulunamadiHatasi` (`"Bulunamadı"`) | `BulunamadiHatasi: RZ-9999 numaralı rezervasyon bulunamadı.` | **GEÇTİ** *(UI bekliyor)* |
| **10** | Aynı oda no ile ikinci oda ekle | `DogrulamaHatasi`, eklenmez | `DogrulamaHatasi: 101 numaralı oda zaten mevcut.` | **GEÇTİ** *(UI bekliyor)* |
| **11** | Aktif rezervasyonu olan odayı sil | `OdaSilinemezHatasi`, oda silinmez | `OdaSilinemezHatasi` fırlatıldı; oda `201` korundu (`Oda 201 silinemez: RZ-0001 numaralı aktif rezervasyon bulunuyor.`) | **GEÇTİ** *(UI bekliyor)* |
| **12** | Admin yanlış şifre (3 denemede 30 sn kilit) | `YetkiHatasi` + 30 sn kilit | 3 denemede kilitlendi: `3 kez hatalı giriş yapıldı. Hesap 30 saniye kilitlendi. Lütfen 30 saniye sonra tekrar deneyin.` | **GEÇTİ** *(UI bekliyor)* |
| **13** | Oda fiyatını değiştir, kapat-aç | Yeni fiyat (`1950`) JSON'dan yüklenir | Yeniden yüklenen oda `101` fiyatı: `1950 TL` | **GEÇTİ** *(UI bekliyor)* |
| **14** | Rezervasyon tarihi güncelleme (çakışma / uzatma) | Çakışma reddi + 1 gün uzatma kabul (`16200 TL`) | Çakışma `CakismaHatasi` verdi; uzatma 6 gece / `16200 TL` oldu | **GEÇTİ** *(UI bekliyor)* |
| **15** | İptal edilen rezervasyon geliri | Gelire dahil değil (toplam `4500 TL`) | `toplam=4500`, `tipe_gore={'Tek Kişilik': 4500}`, `aylik={'2026-12': 4500}` | **GEÇTİ** *(UI bekliyor)* |
| **16** | `odalar.json` ve `admin.json` sil / boz | Çökmez, 20 varsayılan oda ve varsayılan admin ile açılır | 20 varsayılan oda yüklendi, `admin/1234` ile giriş yapıldı | **GEÇTİ** *(UI bekliyor)* |
| **17** | Admin çıkış sonrası yetki ayrımı | Çıkışta oturum kapanır, tekrar şifre ister | Çıkış sonrası erişim `YetkiHatasi` verdi; tekrar doğru şifreyle açıldı *(UI'da `app.admin_girisli` ile doğrulanacak)* | **GEÇTİ** *(UI bekliyor)* |

> [!TIP]
> **Hata Yönlendirme Kuralı:** Arayüz entegrasyonu sırasında yukarıdaki senaryolardan herhangi biri başarısız olursa; rezervasyon/arama hataları **Selim**'e, oda/veri/doğrulama hataları **Barış**'a, yetki/istatistik hataları **Erdem**'e bildirilir.

---

## 11. Sonuç ve Değerlendirme *(Ortak Bölüm — Taslak)*

### 11.1 Karşılaşılan Problemler ve Uygulanan Çözümler
1. **Türkçe Büyük/Küçük Harf Dönüşümü (`İ` / `I` Sorunu):** Standart Python `str.lower()` metodu `"İlker"` kelimesini birleştirici nokta karakteriyle (`"i̇lker"`) dönüştürdüğü için arama eşleşmeleri bozuluyordu. `Otel._kucult()` içinde `str(metin).replace("İ", "i").replace("I", "ı").lower()` uygulanarak Türkçe aramalar hatasız hâle getirildi.
2. **Oda Numarası Arama Kısmi Eşleşmesi:** `"10"` arandığında `101–110` odalarının yanlışlıkla listelenmesini önlemek için `rezervasyon_ara()` içinde oda numarası tam eşleşme (`anahtar == str(rez.oda_no)`) ile kontrol edildi.
3. **Rezervasyon Numarası Üretiminde `len() + 1` Tuzağı:** Kayıt sayısına göre numara üretmek silme/bozuk veri durumunda aynı numarayı tekrar üretebilir. `_yeni_rez_no()` mevcut en büyük sayısal soneki bulup `+ 1` ekleyecek şekilde tasarlandı.
4. **Silinmiş Oda İstatistik Çökme Riski:** Geçmiş rezervasyonu olan bir oda silindiğinde `IstatistikServisi` içindeki `oda_bul(rez.oda_no)` çağrısı `BulunamadiHatasi` fırlatabilirdi. İlgili metotlar `try ... except BulunamadiHatasi: continue` ile koruma altına alındı.
5. **Treeview Başlangıç Sıfırı (`0532...`) Tuzağı *(UI Tasarım Notu)*:** Tkinter `Treeview` satır değerlerini sayıya çevirip telefonun başındaki `0`'ı silebileceğinden, satır kimliği olarak `iid` (rezervasyon no / oda no) kullanılması kararlaştırıldı.

### 11.2 Sınırlılıklar
- Veriler tekil JSON dosyalarında tutulduğu için çok kullanıcılı eşzamanlı (ağ üzerinden aynı anda yazma) senaryolar için tasarlanmamıştır.
- Tarih seçimi, harici paket (`tkcalendar`) bağımlılığı oluşturmamak için metin girişi (`GG.AA.YYYY`) ve `dogrulama.tarih_coz` doğrulamasıyla yapılmaktadır.
- Bu belge hazırlandığı aşamada `ui/` arayüz katmanı henüz kodlanmamış olup doğrulamalar `core/` ve `models/` katmanları üzerinde konsoldan tamamlanmıştır.

### 11.3 Gelecek Geliştirmeler
- JSON depolama katmanının `VeriDeposu` arayüzü korunarak SQLite veya PostgreSQL veritabanına taşınması,
- Yönetici istatistik sayfasına `matplotlib` (`FigureCanvasTkAgg`) ile aylık gelir ve oda tipi dağılım grafiklerinin eklenmesi,
- Hafta sonu / yüksek sezon dinamik fiyatlandırma ve erken rezervasyon indirimi kurallarının `Otel.ucret_hesapla()` içine dahil edilmesi,
- Rezervasyon oluşturma ve iptal işlemlerinde müşteriye otomatik e-posta veya SMS bilgilendirmesi gönderilmesi.

---
---

# BÖLÜM B: PROJE SUNUMU VE CANLI DEMO REHBERİ

> **Hedef:** 10 dakikalık sunumda hem projenin OOP/katmanlı mimarisini net anlatmak hem de **Kod Hâkimiyeti (10 Puan)** bölümünde her ekip üyesinin sistemi eksiksiz savunabilmesini sağlamak.

## B.1 Slayt Akışı (7 Slaytlık Sunum İskeleti)

| Slayt | Başlık | İçerik ve Anlatılacak Anahtar Noktalar | Sorumlu |
|---|---|---|---|
| **1** | **Kapak & Proje Amacı** | Mini Otel Rezervasyon Sistemi; ekip üyeleri (Selim, Barış, Erdem); çözülen problem (manuel takip ve çift rezervasyon hatalarını önleme). | Ortak |
| **2** | **Kullanılan Teknolojiler** | Python 3 standart kütüphane gücü (`tkinter/ttk`, `json`, `datetime`, `hashlib`, `time`, `math`, `os`). Harici kurulum gerektirmeden her bilgisayarda `python main.py` ile çalışabilme; `config.py` mutlak yol (`__file__`). | Barış |
| **3** | **Katmanlı Mimari & Altın Kural** | `PROJE_PLANI.md` Bölüm 1 diyagramı (`ui → core → models`). **Altın Kural** vurgusu ve bu sayede arayüz olmadan **213 konsol testinin** (`97 + 99 + 17`) çalıştırılabilmesi. | Erdem / Barış |
| **4** | **Çekirdek Algoritmalar** | 1) `[giris, cikis)` yarı açık aralık çakışma formülü (`g1 < c2 and g2 < c1`) — Selim.<br>2) `OtelHatasi` istisna hiyerarşisi ve JSON hata toleransı — Barış.<br>3) SHA-256 + 30 sn kilit (`YetkiServisi`) ve sıfıra bölme korumalı dinamik doluluk/gelir (`IstatistikServisi`) — Erdem. | Selim, Barış, Erdem |
| **5** | **Müşteri Paneli Ekranları** | Odalar listesi (tip filtresi), Oda Ara & Rezervasyon (önizleme + `RZ-XXXX` üretimi), Sorgula & İptal sekmeleri ekran görüntüleri. | Selim / Ortak |
| **6** | **Yönetici Paneli Ekranları** | Özet kartları, Oda CRUD (aktif rez. silme engeli), Rezervasyon Güncelleme (`haric_rez_no`), Müşteri Listesi, Doluluk çubuğu (`Progressbar`) ve Gelir/İstatistik sayfası. | Erdem |
| **7** | **Canlı Demo & Soru-Cevap** | Uygulama üzerinden uçtan uca canlı senaryo gösterimi + kod hâkimiyeti soruları (özellikle tarih çakışması ve istisna akışı). | Tüm Ekip |

---

## B.2 Sunumda Gösterilecek Mimari Diyagram (`PROJE_PLANI.md` Bölüm 1)

```text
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

### Sunumun "Altın Kural"ı *(Mutlaka Sesli Söyleyin)*
> 1. **UI dosyaları asla `json` açmaz, asla tarih çakışması veya ücret hesaplamaz.**
> 2. **Core dosyaları asla `tkinter` / `messagebox` import etmez.** Hata olduğunda `core/hatalar.py` içindeki özel bir **`OtelHatasi` fırlatır**, UI bunu tek bir `except OtelHatasi` ile yakalayıp kullanıcıya gösterir.
> 3. **Sonuç:** Tüm iş mantığı arayüzden bağımsız olarak konsoldan test edilebilir (`213/213` otomatik test geçti: `97` algoritma + `99` servis + `17` senaryo).

---

## B.3 Adım Adım Canlı Demo Senaryosu

*(Not: Arayüz entegrasyonu tamamlandıktan sonra uygulama üzerinden aşağıdaki sırayla uygulanır; demo öncesi `data/rezervasyonlar.json` temiz başlangıç durumunda `[]` olmalıdır.)*

### Adım 1 — Rezervasyon Oluşturma (Müşteri Paneli)
1. **Ana Ekran**dan **"Müşteri Paneli"** butonuna tıkla.
2. **"Oda Ara & Rezervasyon"** sekmesinde:
   - Giriş: `15.12.2026`
   - Çıkış: `18.12.2026`
   - Kişi: `2`
   girip **"Ara"** butonuna bas.
3. Sonuç tablosunda Oda `201` (`Çift Kişilik`, 2 kişi, `2700 TL`) seç.
4. Müşteri bilgilerini (`Ad`, `Soyad`, `Telefon`, örn. `05321234567`) girip **"Devam"** butonuna bas.
5. Açılan onay penceresinde (**`rezervasyon_onizle`**) **3 gece × 2700 TL = 8100 TL** hesabını jüriye göster ve onayla.
6. Üretilen **`RZ-0001`** numarasını not et.

### Adım 2 — Çakışma Denemesi ve Çıkış Günü Kuralı
1. Aynı sekmede tarihleri `16.12.2026 – 19.12.2026` (2 kişi) yapıp tekrar **"Ara"** butonuna bas.
2. **Beklenen:** Oda `201`'in listede **görünmediğini** göster (`15–18` ile `16–19` çakışıyor).
3. Ardından giriş tarihini çıkış günü olan **`18.12.2026 – 20.12.2026`** yapıp **"Ara"** butonuna bas.
4. **Beklenen:** Oda `201`'in **müsait olarak listelendiğini** göster (`[giris, cikis)` yarı açık aralık kanıtı).

### Adım 3 — Rezervasyon İptali ve Yeniden Müsaitlik
1. **"Sorgula / İptal"** sekmesine geç, **`RZ-0001`** yazıp **"Sorgula"** butonuna bas; müşteri, oda ve `8100 TL` bilgilerini göster.
2. **"İptal Et"** butonuna basıp onay ver (`durum = "İptal"`).
3. Tekrar **"Oda Ara & Rezervasyon"** sekmesine dönüp `16.12.2026 – 19.12.2026` araması yap; Oda `201`'in **yeniden müsait hâle geldiğini** kanıtla.
4. *(Admin demosu için dolu oda ve gelir göstermek amacıyla `15.12.2026 – 18.12.2026` tarihine Oda `201` için yeni bir aktif `RZ-0002` rezervasyonu oluştur.)*

### Adım 4 — Admin Giriş, Doluluk & Gelir Kontrolü
1. **"Ana Sayfaya Dön"** → **"Yönetici Girişi"** ekranına geç.
2. Önce bilerek **1 kez yanlış şifre** gir → `YetkiHatasi` mesajının gösterildiğini ve panelin açılmadığını göster *(3 kez yanlışta 30 sn kilitlendiğini sözlü vurgula)*.
3. Doğru kullanıcı adı (`admin`) ve şifreyle giriş yap (`data/admin.json` SHA-256 doğrulaması).
4. **Özet** ve **Doluluk** sayfalarında tarihi `16.12.2026` seç:
   - `20` odadan `1`'inin dolu (`201`), `19`'unun boş olduğunu ve doluluk oranının **`%5.0`** hesaplandığını göster.
5. **Gelir & İstatistik** sayfasında:
   - Toplam rezervasyon: `2`, Aktif: `1`, İptal: `1`
   - Toplam gelir: **`8100 TL`** (iptal edilen `RZ-0001` tutarının **dahil edilmediğini** vurgula!).
6. **"Çıkış"** butonuna basarak `app.admin_girisli` bayrağının sıfırlandığını ve geri dönüşte tekrar şifre istendiğini göster.

---

## B.4 Çapraz Kod Hâkimiyeti (10 Puan) Hızlı Hatırlatma Soruları
1. **"İki tarih aralığının çakıştığını nasıl anlıyorsunuz?"**
   - `giris1 < cikis2 and giris2 < cikis1` (`[giris, cikis)` yarı açık aralık; çünkü çıkış günü oda boşalır).
2. **"Rezervasyon güncellerken kendi eski tarihiyle neden çakışmıyor?"**
   - `oda_musait_mi(..., haric_rez_no=rez.no)` çağrısı ile güncellenen rezervasyonun kendisi döngüde atlanır.
3. **"Oda fiyatı değişirse eski rezervasyonların geliri neden bozulmuyor?"**
   - `toplam` ve `gece` alanları rezervasyon oluşturulduğu anda hesaplanıp JSON'da dondurulur.
4. **"Arayüzde olmayan bir kodu veya hatayı nasıl yakalıyorsunuz?"**
   - Core katmanı `core/hatalar.py` içindeki `OtelHatasi` alt sınıflarını fırlatır; UI tek `except OtelHatasi as e` ile yakalayıp gösterir.
5. **"20 odanın 15'i doluysa doluluk nasıl hesaplanır, hiç oda yoksa program çöker mi?"**
   - `IstatistikServisi.doluluk_orani(tarih)` `giris <= tarih < cikis` kuralıyla aktifleri sayar (`15/20 * 100 = %75.0`). Oda sayısı `0` ise `ZeroDivisionError` oluşmaması için doğrudan `0.0` döndürür.
