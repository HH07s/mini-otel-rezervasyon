# Ekip Geliştirme, Mimari ve Sistem Uyumluluk Kuralları

Bu doküman, `mini-otel-rezervasyon` projesine özellikle **UI / Tkinter** ve **yeni özellik** eklerken mevcut mimariyi, Yapay Zekâ Sohbet Asistanı entegrasyonunu ve Windows / macOS / Linux kararlılığını korumak için uyulması gereken kuralları özetler.

---

## 1. Dokunulmaması Gerekenler

- **Rezervasyon motoru ve veri modelleri (`core/`, `models/`):**
  - `Otel` tarih çakışması algoritmasına, ücret hesabına ve mevcut metot imzalarına gerekmedikçe müdahale etmeyin.
  - `core/` ve `models/` dosyalarına **asla** `tkinter` veya `messagebox` import etmeyin; hataları `OtelHatasi` alt sınıflarıyla fırlatın.
- **Mevcut JSON veri şemaları (`data/odalar.json`, `data/rezervasyonlar.json`, `data/admin.json`):**
  - Şemaları değiştirmeyin; deneme amaçlı oluşturduğunuz test kayıtlarını git'e commit etmeyin.
- **Chatbot backend mimarisi (`chatbot/__init__.py`):**
  - Chatbot tüm backend'i tek dosyada tutacak şekilde sadeleştirilmiştir (`soru_sor`, `musteri_kaydet`, `telegram_gonder`, `hazir_mi`, `otel_oda_ozeti`).
  - Ayrı sunucu (FastAPI/LangServe), yeni dosya yığını veya gereksiz soyutlama katmanları eklemeyin.
  - Chatbot **asla** rezervasyon oluşturmaz, iptal etmez veya `Otel` nesnesini değiştirmez (yalnızca `otel.odalari_getir()` ile salt-okunur bilgi alır).
- **Gizli ve kişisel dosyalar:**
  - `.env` ve `data/potansiyel_musteriler.json` dosyalarını **asla** git'e eklemeyin (`.gitignore` ile korunur).
  - API anahtarlarını (Gemini, Telegram) hiçbir `.py` dosyasına veya `.env.example` dosyasına yazmayın.

---

## 2. UI ve Tkinter Geliştirme Kuralları

### A. Mimari ve Bağlantılar
- `ui/` katmanı **asla** doğrudan JSON dosyası açmaz veya tarih çakışması hesaplamaz; yalnızca `self.app.otel`, `self.app.istatistik`, `self.app.yetki` ve `chatbot` fonksiyonlarını çağırır.
- **`ui/app.py`:** `App(otel, istatistik, yetki)` imzasını, üst menüdeki `✦ Otel Asistanı` butonunu ve tüm sayfaların `Sayfa` taban sınıfından (`yenile()`, `gizlendi()`) türemesini koruyun.
- **`ui/musteri_paneli.py`:**
  - Sağ alttaki `✦ AI Asistan` butonunu (`btn_asistan_fab`) ve `asistani_ac_kapat()` akışını silmeyin.
  - `ChatbotPanel`'in ilk tıklamada (lazy) oluşturulma yapısını koruyun.
  - `_on_global_mousewheel` içindeki `self.chatbot_panel.kaydir(birim)` yönlendirmesini bozmayın.
- Ortak renkler, yazı tipleri ve tablo yapısı için `ui/ortak.py` içindeki `RENK`, `FONT_*`, `Sayfa` ve `Tablo` bileşenlerini kullanın.

### B. Çökme (Segfault) Önleme Kuralları — *Kritik*
- **`tk.Text` widget'ı kullanmayın:** Ubuntu 22.04 (`libtk8.6 8.6.12`) üzerinde `tk.Text` C seviyesinde segfault'a yol açtığı için projeden tamamen kaldırılmıştır.
  - Çok satırlı metin/mesaj alanları için `tk.Canvas + tk.Frame + tk.Label` yapısını (bkz. `ui/chatbot_panel.py`),
  - Kullanıcı metin girişi için `tk.Entry` kullanın.
- **Yeni bileşenlerde 4-byte renkli emoji (`💬`, `📩` vb.) kullanmayın:** `libxft2 2.3.4` bulunan Linux sistemlerde çizim çökmesine neden olabilir. Düz metin veya güvenli tek renk semboller (`✦`, `✕`, `•`) tercih edin.
- **Kapanış ve modal dialog koruması:** `gizlendi()`, `<Destroy>` ve `messagebox` çağrılarından sonra herhangi bir widget'a erişmeden önce `winfo_exists()` kontrolü yapın ve `tk.TclError` yakalayın.

### C. Thread ve Ağ Çağrıları
- Gemini, Telegram veya uzun süren tüm işlemler `threading.Thread(..., daemon=True)` içinde çalışmalıdır; arayüz donmamalıdır.
- **Arka plan thread'inden hiçbir Tkinter metodu (`config`, `insert`, `after` dahil) çağırmayın.**
  - Doğru desen: Worker thread sonucu `queue.Queue` içine bırakır; ana thread `self.after(50, ...)` döngüsüyle okuyup arayüzü günceller (örnek: `ui/chatbot_panel.py`).
  - Widget yok edilirken aktif `after` zamanlayıcılarını `after_cancel` ile iptal edin.

---

## 3. Sistem ve Platform Uyumluluğu (Windows / macOS / Linux)

- **Python sürümü:** Geliştirme ve sunum için **Python 3.10 – 3.12** önerilir (`chromadb` / `langchain-chroma` kararlılığı için). Yeni dosyalarda modern tip ipucu kullanıyorsanız dosya başına `from __future__ import annotations` ekleyin.
- **Dosya yolları:** Göreli yol (`"data/odalar.json"`, `".env"`) yerine her zaman `config.PROJE_KLASORU` üzerinden oluşturulan mutlak yolları kullanın. Uygulama farklı bir dizinden (`python /yol/main.py`) çalıştırılsa bile sorunsuz açılmalıdır.
- **Karakter kodlaması:** Tüm dosya okuma/yazma işlemlerinde `encoding="utf-8"` (JSON yazarken ayrıca `ensure_ascii=False`) kullanın.
- **Fare tekerleği (MouseWheel):** Windows (`delta=±120`), macOS (`delta=±1`) ve Linux (`<Button-4>` / `<Button-5>`) farklı olay üretir. Yeni kaydırılabilir alanlarda `MusteriPaneli._mousewheel_birimi(event)` mantığını kullanın.
- **Çevrimdışı / bağımlılıksız çalışma:** `requirements.txt` kurulu olmasa, `.env` eksik olsa veya internet kesilse bile rezervasyon ve yönetici panelleri çökmeden çalışmaya devam etmelidir.

---

## 4. Chatbot ve Veri Gizliliği Kuralları

- Bot yalnızca bilgi verme ve ön talep alma amaçlıdır; kesin rezervasyon veya iptal yapmaz.
- Potansiyel müşteri kaydı (`musteri_kaydet`) **açık kullanıcı onayı (`onay=True`) olmadan** oluşturulamaz.
- Potansiyel müşteri toplama formunda **T.C. kimlik numarası istenmez ve saklanmaz**.
- Telegram bildirimi yalnızca `Ad Soyad`, `Telefon` ve `Talep Özeti` bilgilerini içerir.

---

## 5. Commit ve Push Öncesi Zorunlu Kontrol Listesi

Değişiklikleri `main`'e göndermeden önce aşağıdaki kontrolleri mutlaka yapın:

1. **Sözdizimi ve mevcut testler (tümü geçmeli):**
   ```bash
   python3 -m test.test_algoritma
   python3 -m test.test_servisler
   python3 -m test.test_senaryolar
   ```
2. **Canlı arayüz kontrolü:**
   - Uygulamayı başlatıp **✦ AI Asistan** butonunu açın, **İletişim Bırak** formuna geçip sohbete dönün, paneli kapatın ve uygulamayı kapatın (konsolda hata/çökme olmamalı).
   - Müşteri rezervasyon arama, sorgulama/iptal ve yönetici girişinin çalışmaya devam ettiğini kontrol edin.
3. **Git temizlik kontrolü (`git status`):**
   - `.env`, `data/potansiyel_musteriler.json` ve yerel deneme amaçlı değiştirilmiş `data/*.json` dosyalarının commit listesinde olmadığından emin olun.
