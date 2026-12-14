# Kurulum ve Sistem Gereksinimleri

Bu doküman, **Grand Horizon Resort & Spa — Mini Otel Rezervasyon Sistemi** projesini yeni bir bilgisayarda (Windows, macOS veya Linux) sıfırdan kurup çalıştırmak için gereken tüm sistem ve Python bağımlılıklarını listeler.

---

## 1. Sistem Gereksinimleri

- **Python Sürümü:** `Python 3.10`, `3.11` veya `3.12` *(Yapay zekâ asistanı için `langchain-chroma` / `chromadb` paketleri bu sürümlerde en kararlı şekilde çalışır.)*
- **Ekran Çözünürlüğü:** En az `1060 × 680` (önerilen: `1280 × 800` veya üzeri).
- **Tkinter (GUI Kütüphanesi):**
  - **Windows:** [python.org](https://www.python.org/downloads/) resmi kurulumunda dahili gelir (*"tcl/tk and IDLE"* seçeneğinin işaretli olduğundan emin olun).
  - **macOS:** Resmi Python kurulumunda dahili gelir. Homebrew kullanıyorsanız:
    ```bash
    brew install python-tk@3.12
    ```
  - **Linux (Ubuntu / Debian):**
    ```bash
    sudo apt update && sudo apt install -y python3-tk python3-venv
    ```
  - **Linux (Fedora):**
    ```bash
    sudo dnf install -y python3-tkinter
    ```
  - **Linux (Arch):**
    ```bash
    sudo pacman -S tk
    ```

---

## 2. Python Bağımlılıkları (`requirements.txt`)

| Paket | Minimum Sürüm | Kullanıldığı Yer | Zorunluluk |
|---|---|---|---|
| `Pillow` | `>=10.0.0` | Giriş ekranları (`ui/giris_arkaplan.py`) dinamik pencere ölçekleme ve yumuşak soldan sağa animasyon | Önerilen *(yoksa `tk.PhotoImage` yedeği devreye girer)* |
| `matplotlib` | `>=3.8.0` | Yönetici paneli istatistik ve gelir grafikleri (`ui/admin/istatistik_sayfasi.py`) | Opsiyonel *(yoksa grafik alanı metin özetine düşer)* |
| `python-dotenv` | `>=1.0.0` | `.env` dosyasından API anahtarlarını yükleme (`chatbot/__init__.py`) | Yalnızca AI Asistan için |
| `langchain` | `>=1.0.0` | Otel AI sohbet asistanı zinciri (`chatbot/__init__.py`) | Yalnızca AI Asistan için |
| `langchain-google-genai` | `>=4.0.0` | Google Gemini sohbet ve embedding modeli (`chatbot/__init__.py`) | Yalnızca AI Asistan için |
| `langchain-core` | `>=1.0.0` | Prompt ve Runnable çekirdeği (`chatbot/__init__.py`) | Yalnızca AI Asistan için |
| `langchain-chroma` | `>=0.2.6` | Otel bilgi tabanı vektör araması (RAG) | Yalnızca AI Asistan için |

> **Çevrimdışı / Bağımlılıksız Çalışma:** Rezervasyon motoru, müşteri hesabı, 3B oda görünümü ve yönetici paneli yalnızca Python standart kütüphanesi + Tkinter ile de çökmeden çalışır. Ancak tüm görsel efektlerin (giriş animasyonları + yönetici grafikleri) eksiksiz çalışması için en azından `Pillow` ve `matplotlib`, AI Asistan için tüm `requirements.txt` paketlerinin kurulması önerilir.

---

## 3. Hızlı Kurulum Adımları

### A. Depoyu Klonlayın
```bash
git clone https://github.com/HH07s/mini-otel-rezervasyon.git
cd mini-otel-rezervasyon
```

### B. Sanal Ortam Oluşturun ve Paketleri Kurun

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

*(Yalnızca arayüz ve grafikleri denemek, AI Asistanı kurmadan hızlıca başlamak isterseniz: `pip install Pillow matplotlib` yeterlidir.)*

---

## 4. Ortam Değişkenleri (`.env` — Yalnızca AI Asistan ve Telegram İçin)

AI Otel Asistanını etkinleştirmek için örnek dosyayı kopyalayıp kendi anahtarlarınızı girin:

```bash
cp .env.example .env
```

`.env` içeriği:
```env
# Google Gemini API (AI Otel Asistanı için)
GOOGLE_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_EMBEDDING_MODEL=gemini-embedding-2-preview

# Telegram Yönetici Bildirimi (Opsiyonel)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_telegram_bot_chat_id_here
```

> `.env` dosyası `.gitignore` ile korunur; asla Git'e eklemeyin. `.env` olmadan da uygulamanın tüm rezervasyon ve yönetici özellikleri sorunsuz çalışır.

---

## 5. Uygulamayı Çalıştırma

Sanal ortam aktifken:
```bash
python main.py
```

- **Varsayılan Yönetici Girişi:** `admin` / `1234` *(ilk kurulumda `data/admin.json` yoksa otomatik oluşturulur)*.
- **Müşteri Girişi:** Uygulama içindeki **Kayıt Ol** sekmesinden telefon ve en az 6 karakterli şifre ile yeni hesap açabilirsiniz.

---

## 6. Test ve Doğrulama Komutları

Kurulum sonrası tüm birim ve senaryo testlerini çalıştırmak için:

```bash
python -m test.test_algoritma
python -m test.test_servisler
python -m test.test_senaryolar
python -m test.test_hesap
python -m test.test_giris_arkaplan
```
