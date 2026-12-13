"""Otel Müşteri Destek Asistanı — LangChain + Chroma + Gemini RAG ve Telegram bildirimi."""

from __future__ import annotations

from datetime import datetime
import json
import os
import threading
import urllib.error
import urllib.request

import config
from core import dogrulama
from core.hatalar import DogrulamaHatasi

try:
    from dotenv import load_dotenv

    load_dotenv(os.path.join(config.PROJE_KLASORU, ".env"))
except ImportError:
    pass

# langchain-google-genai GOOGLE_API_KEY bekler; .env'de GEMINI_API_KEY tanımlıysa onu kullan.
if not os.getenv("GOOGLE_API_KEY") and os.getenv("GEMINI_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-2-preview")

# Kolayca düzenlenebilir örnek otel bilgi dokümanları (6 konu)
OTEL_BILGILERI = [
    (
        "oda-tipleri",
        "Oda Tipleri, Kapasiteler ve Fiyatlandırma: Otelimizde Tek Kişilik (1 kişi), "
        "Çift Kişilik (2 kişi), Aile Odası (4 kişi) ve Suit (3 kişi) oda tipleri bulunur. "
        "Tüm odalarda ücretsiz Wi-Fi, klima, TV ve minibar mevcuttur. Güncel gecelik oda "
        "fiyatları ve kapasiteler sistemdeki canlı oda bilgisinden alınır.",
    ),
    (
        "rezervasyon-kurallari",
        "Rezervasyon Kuralları: En az 1 gecelik konaklama için rezervasyon yapılabilir. "
        "Rezervasyon için 18 yaş sınırı vardır ve girişte geçerli kimlik belgesi istenir. "
        "Bu sohbet asistanı kesin rezervasyon oluşturmaz, iptal etmez veya onaylamaz; "
        "kesin işlem için ekrandaki Rezervasyon bölümünü veya resepsiyonu kullanmalısınız.",
    ),
    (
        "giris-cikis",
        "Giriş ve Çıkış Saatleri: Otele giriş (check-in) saati 14:00, çıkış (check-out) "
        "saati 12:00'dir. Erken giriş ve geç çıkış talepleri oda müsaitliğine bağlıdır ve "
        "resepsiyon onayıyla ek ücrete tabi olabilir. 7/24 resepsiyon ve ücretsiz bavul emaneti vardır.",
    ),
    (
        "iptal-degisiklik",
        "İptal ve Değişiklik Koşulları: Giriş tarihinden en az 48 saat öncesine kadar yapılan "
        "iptaller ücretsizdir. 48 saatten az süre kala yapılan iptallerde veya giriş yapılmaması "
        "durumunda 1 gecelik ücret kesintisi uygulanır. Tarih değişiklikleri müsaitliğe ve fiyat "
        "farkına göre yapılır. İptal işlemi giriş yaptıktan sonra Rezervasyonlarım bölümünden yapılabilir.",
    ),
    (
        "cocuk-evcil-ek-hizmet",
        "Çocuk, Evcil Hayvan ve Ek Hizmetler: 0-6 yaş arası 1 çocuk ücretsiz konaklayabilir, "
        "7-12 yaş için indirimli ek yatak sağlanır. 8 kg'a kadar küçük ırk evcil hayvanlar ön "
        "bildirim ve ek temizlik ücretiyle belirli odalarda kabul edilir. Ek hizmetler arasında "
        "açık büfe kahvaltı, spa, havuz, otopark ve ücretli havaalanı transferi bulunur.",
    ),
    (
        "odeme-secenekleri",
        "Ödeme Seçenekleri: Kredi kartı, banka kartı, havale/EFT ve tesiste nakit ödeme kabul "
        "edilir. Belirtilen gecelik fiyatlara KDV ve sabah kahvaltısı dahildir. Kurumsal fatura "
        "ve taksit seçenekleri için resepsiyonla iletişime geçebilirsiniz.",
    ),
]

SISTEM_PROMPT = """Sen Grand Horizon Resort & Spa otelinin yardımcı yapay zekâ asistanısın.
Kurallar:
1. Yalnızca verilen 'Bağlam' ve 'Canlı Otel Oda Bilgileri' bölümündeki bilgilere dayanarak kısa, nazik ve Türkçe cevap ver.
2. Verilen bilgilerde yer almayan konularda kesinlikle tahmin yürütme; misafiri yetkili otel personeline yönlendir.
3. Kendi başına rezervasyon oluşturma, iptal etme veya rezervasyonun kesinleştiğini söyleme. Kesin işlem için ekrandaki Rezervasyon bölümünü veya yetkili personeli işaret et.
4. Misafir geri dönüş isterse 'İletişim Bırak' formunu doldurabileceğini hatırlat. T.C. kimlik numarası isteme."""

# Vectorstore ve LLM ilk soruda bir kez oluşturulup önbellekte tutulur.
_rag_kilit = threading.Lock()
_retriever = None
_llm = None
_prompt = None


def hazir_mi() -> bool:
    """Gemini API anahtarının tanımlı olup olmadığını döndürür."""
    return bool(os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"))


def otel_oda_ozeti(otel) -> str:
    """Mevcut Otel nesnesinden oda tiplerini, kapasiteleri ve fiyatları salt-okunur özetler."""
    if otel is None:
        return "Canlı oda bilgisi mevcut değil."

    odalar = otel.odalari_getir()
    if not odalar:
        return "Sistemde kayıtlı oda bulunamadı."

    gruplar = {}
    for oda in odalar:
        grup = gruplar.setdefault(oda.tip, {"adet": 0, "kapasite": set(), "fiyat": set()})
        grup["adet"] += 1
        grup["kapasite"].add(oda.kapasite)
        grup["fiyat"].add(oda.fiyat)

    satirlar = [f"Toplam {len(odalar)} oda:"]
    for tip, bilgi in gruplar.items():
        kap = "/".join(str(k) for k in sorted(bilgi["kapasite"]))
        fiyatlar = sorted(bilgi["fiyat"])
        fiyat_metni = (
            f"{fiyatlar[0]:,} TL"
            if len(fiyatlar) == 1
            else f"{fiyatlar[0]:,} - {fiyatlar[-1]:,} TL"
        )
        satirlar.append(f"- {tip}: {bilgi['adet']} oda, kapasite {kap} kişi, gecelik {fiyat_metni}")
    return "\n".join(satirlar)


def _rag_bilesenlerini_hazirla():
    """LangChain + Chroma + Gemini bileşenlerini ilk kullanımda oluşturur."""
    global _retriever, _llm, _prompt
    with _rag_kilit:
        if _retriever is not None and _llm is not None and _prompt is not None:
            return _retriever, _llm, _prompt

        from langchain_chroma import Chroma
        from langchain_core.documents import Document
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_core.runnables import RunnableLambda
        from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

        documents = [
            Document(page_content=icerik, metadata={"source": kaynak})
            for kaynak, icerik in OTEL_BILGILERI
        ]
        vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL),
        )
        _retriever = RunnableLambda(vectorstore.similarity_search).bind(k=3)
        _llm = ChatGoogleGenerativeAI(model=GEMINI_MODEL)
        _prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SISTEM_PROMPT),
                (
                    "human",
                    "Soru: {question}\n\n"
                    "Canlı Otel Oda Bilgileri:\n{oda_bilgisi}\n\n"
                    "Bağlam:\n{context}",
                ),
            ]
        )
        return _retriever, _llm, _prompt


def soru_sor(soru: str, otel=None) -> str:
    """Kullanıcı sorusunu LangChain + Chroma + Gemini RAG zinciriyle yanıtlar."""
    temiz_soru = (soru or "").strip()
    if not temiz_soru:
        return "Lütfen bir soru yazın."

    if not hazir_mi():
        return "Gemini API anahtarı (.env -> GOOGLE_API_KEY veya GEMINI_API_KEY) tanımlı değil."

    try:
        from langchain_core.runnables import RunnableLambda, RunnablePassthrough

        retriever, llm, prompt = _rag_bilesenlerini_hazirla()
        chain = (
            {
                "context": retriever,
                "oda_bilgisi": RunnableLambda(lambda _: otel_oda_ozeti(otel)),
                "question": RunnablePassthrough(),
            }
            | prompt
            | llm
        )
        response = chain.invoke(temiz_soru)
    except ImportError as exc:
        return (
            "Yapay zekâ asistanı için gerekli kütüphaneler eksik "
            f"({exc.name}). 'pip install -r requirements.txt' ile kurabilirsiniz."
        )
    except Exception as exc:
        mesaj = str(exc)
        for anahtar in (os.getenv("GOOGLE_API_KEY", ""), os.getenv("GEMINI_API_KEY", "")):
            if anahtar and anahtar in mesaj:
                mesaj = mesaj.replace(anahtar, "***")
        return f"Asistan yanıt verirken bir hata oluştu: {mesaj}"

    icerik = getattr(response, "content", response)
    if isinstance(icerik, list):
        parcalar = [
            p.get("text", str(p)) if isinstance(p, dict) else str(p)
            for p in icerik
        ]
        return "".join(parcalar).strip()
    return str(icerik).strip()


def telegram_gonder(kayit: dict) -> tuple[bool, str]:
    """Yeni potansiyel müşteri kaydını Telegram Bot API (sendMessage) ile yöneticiye bildirir."""
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return False, "Telegram ayarları (.env) tanımlı olmadığı için bildirim gönderilmedi."

    mesaj = (
        "Yeni Potansiyel Müşteri\n"
        f"Ad Soyad: {kayit['ad']} {kayit['soyad']}\n"
        f"Telefon: {kayit['telefon']}\n"
        f"Talep Özeti: {kayit['talep_ozeti']}"
    )
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    veri = json.dumps({"chat_id": chat_id, "text": mesaj}, ensure_ascii=False).encode("utf-8")
    istek = urllib.request.Request(
        url,
        data=veri,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(istek, timeout=10) as yanit:
            sonuc = json.loads(yanit.read().decode("utf-8"))
        if sonuc.get("ok"):
            return True, "Yöneticiye Telegram bildirimi gönderildi."
        return False, "Telegram bildirimi kabul edilmedi."
    except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError):
        return False, "Telegram sunucusuna ulaşılamadı (kayıt yerel dosyada saklandı)."


def musteri_kaydet(
    ad: str,
    soyad: str,
    telefon: str,
    talep_ozeti: str,
    onay: bool = False,
    dosya_yolu: str | None = None,
) -> dict:
    """Açık onaylı potansiyel müşteriyi JSON'a kaydeder ve Telegram bildirimi gönderir."""
    if not onay:
        raise ValueError("Kayıt oluşturmak için müşterinin açık onayı gereklidir.")

    try:
        temiz_ad = dogrulama.ad_dogrula(ad, "Ad")
        temiz_soyad = dogrulama.ad_dogrula(soyad, "Soyad")
        temiz_telefon = dogrulama.telefon_dogrula(telefon)
    except DogrulamaHatasi as exc:
        raise ValueError(str(exc)) from exc

    temiz_ozet = (talep_ozeti or "").strip() or "Genel bilgi / geri dönüş talebi"
    hedef_dosya = dosya_yolu or config.POTANSIYEL_MUSTERILER_DOSYASI

    try:
        with open(hedef_dosya, "r", encoding="utf-8") as f:
            kayitlar = json.load(f)
        if not isinstance(kayitlar, list):
            kayitlar = []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        kayitlar = []

    yeni_kayit = {
        "ad": temiz_ad,
        "soyad": temiz_soyad,
        "telefon": temiz_telefon,
        "talep_ozeti": temiz_ozet,
        "onay": True,
        "olusturma": datetime.now().strftime(config.ZAMAN_FORMATI),
    }
    kayitlar.append(yeni_kayit)

    klasor = os.path.dirname(hedef_dosya)
    if klasor:
        os.makedirs(klasor, exist_ok=True)
    with open(hedef_dosya, "w", encoding="utf-8") as f:
        json.dump(kayitlar, f, ensure_ascii=False, indent=2)

    telegram_ok, telegram_mesaj = telegram_gonder(yeni_kayit)
    return {
        "kayit": yeni_kayit,
        "telegram_ok": telegram_ok,
        "telegram_mesaj": telegram_mesaj,
    }
