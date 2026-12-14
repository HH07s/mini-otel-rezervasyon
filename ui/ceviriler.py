"""Arayüz metinlerinin Türkçe/İngilizce çevirileri.

t("anahtar") aktif dile göre metni döndürür. Veri dosyalarında Türkçe tutulan oda tipi
ve durum bilgileri ekranda gösterilirken oda_tipi_metni() ve durum_metni() ile çevrilir.
"""

import config

USD_KURU = 35.0
_AKTIF_DIL = "tr"

AY_ADLARI = {
    "tr": (
        "",
        "Ocak",
        "Şubat",
        "Mart",
        "Nisan",
        "Mayıs",
        "Haziran",
        "Temmuz",
        "Ağustos",
        "Eylül",
        "Ekim",
        "Kasım",
        "Aralık",
    ),
    "en": (
        "",
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ),
}

AY_KISA_EN = (
    "",
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)

GUN_KISA = {
    "tr": ("Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"),
    "en": ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"),
}

ODA_TIPI_EN = {
    "Tek Kişilik": "Single Room",
    "Çift Kişilik": "Double Room",
    "Aile Odası": "Family Room",
    "Suit": "Suite",
}

DURUM_EN = {
    "Aktif": "Active",
    "İptal": "Cancelled",
}

METINLER = {
    "tr": {
        "pencere_baslik": "Grand Horizon Resort & Spa — Online Rezervasyon",
        "nav_kampanyalar": "Kampanyalar",
        "nav_giris": "Giriş Yap",
        "nav_kayit": "Kayıt Ol",
        "nav_sorgu": "Rezervasyonlarım",
        "nav_cikis": "Çıkış",
        "nav_admin": "Yönetici Girişi",
        "nav_gece": "Gece Modu",
        "nav_gunduz": "Gündüz Modu",
        "nav_ayarlar_ipucu": "Tercihler",
        "hero_baslik": "Denizin Kıyısında Seçkin Bir Kaçış",
        "hero_alt": "Özel plaj, sonsuzluk havuzu ve 3D kat planı ile dilediğiniz odayı anında seçin",
        "arama_baslik": "Grand Horizon Resort & Spa'da Yeriniz Hazır",
        "arama_alt": "3D kat planı ile anında oda seçimi",
        "giris_tarihi": "GİRİŞ TARİHİ",
        "cikis_tarihi": "ÇIKIŞ TARİHİ",
        "kisi_sayisi": "KİŞİ SAYISI",
        "gece_tek": "{n} Gece",
        "gece_cogul": "{n} Gece",
        "tarih_gecersiz": "Geçersiz tarih",
        "oda_bul": "Oda Bul",
        "sekme_rez": "Oda Seçimi & 3D Kat Planı",
        "sekme_sorgu": "Rezervasyonlarım",
        "sekme_odalar": "Tüm Odalar",
        "paneli_gizle": "Paneli Gizle ▲",
        "kapat": "Kapat",
        "ozet_bos": "Arama yapmak için yukarıdaki 'Oda Bul' butonunu kullanın.",
        "ozet_arama": "{giris} → {cikis} ({gece} gece)  •  {kisi} Kişi  •  {sayi} uygun oda bulundu",
        "kat_plani_bilgi": "3D Kat Planı: Müsait (yeşil/altın) bir odaya tıklayarak seçin",
        "oda_secilmedi": "Henüz oda seçilmedi",
        "oda_sec_ipucu": "Soldaki kat planından müsait bir oda seçin",
        "oda_degistir": "Odayı Değiştir",
        "rez_bilgileri": "Rezervasyon Bilgileri",
        "ad": "Ad",
        "soyad": "Soyad",
        "telefon": "Telefon",
        "hesap_giris_uyari": "Rezervasyon yapmak için giriş yapın. Bilgileriniz hesabınızdan otomatik doldurulur.",
        "hesap_giris_btn": "Giriş / Kayıt →",
        "hesap_aktif_bilgi": "Giriş yapılan hesap: {ad}",
        "rez_tamamla": "Rezervasyonu Tamamla",
        "secili_oda_yok": "Seçili Oda Yok",
        "secili_oda_yok_mesaj": "Lütfen soldaki 3D kat planından müsait bir oda seçin.",
        "giris_gerekli": "Giriş Gerekli",
        "giris_gerekli_mesaj": "Rezervasyon yapabilmek için müşteri hesabınızla giriş yapmalısınız.\n\nGiriş / Kayıt ekranına gitmek ister misiniz?",
        "rez_ozet_oda": "Oda {no} • {tip}",
        "rez_ozet_detay": "{giris} → {cikis} ({gece} gece) • Toplam: {toplam}",
        "temalar_baslik": "Otel Temaları & Ayrıcalıklar",
        "temalar_alt": "Grand Horizon Resort & Spa'da konaklamanızı unutulmaz kılan deneyimler",
        "tema_cta_suit": "Suit Odalarını İncele",
        "tema_cta_aile": "Aile Odalarını İncele",
        "tema_cta_kampanya": "Kampanyaları İncele",
        "tema_cta_ara": "Bu Deneyim İçin Oda Ara",
        "yorumlar_baslik": "Misafir Deneyimleri & Yorumları",
        "yorumlar_alt": "Grand Horizon Resort & Spa misafirlerimizin konaklama hikâyeleri ve değerlendirmeleri",
        "yorum_yaz_btn": "+ Yorum Yaz",
        "yorum_form_baslik": "Konaklama Deneyiminizi Paylaşın",
        "yorum_form_alt": "Tamamlanmış konaklamanız için gerçek misafir değerlendirmesi ekleyin",
        "yorum_ad_soyad": "AD SOYAD",
        "yorum_oda_tur": "KALDIĞI ODA TÜRÜ",
        "yorum_puan": "PUAN (5 YILDIZ)",
        "yorum_metin": "YORUMUNUZ",
        "yorum_yayinla": "Yorumu Yayınla",
        "yorum_vazgec": "Vazgeç",
        "yorum_dogrulanmis": "Doğrulanmış Misafir",
        "yorum_basarili_baslik": "Yorumunuz Yayınlandı",
        "yorum_basarili_mesaj": "Değerlendirmeniz teşekkürle kaydedildi ve misafir yorumları arasında yerini aldı.",
        "yorum_hata_baslik": "Yorum Gönderilemedi",
        "yorum_bos_liste": "Henüz yayınlanmış bir misafir değerlendirmesi bulunmuyor.",
        "sss_baslik": "Sıkça Sorulan Sorular",
        "sss_alt": "Rezervasyon süreci, oda tipleri ve otel olanaklarımız hakkında hızlı yanıtlar",
        "asistan_ac": "✦ Otel Asistanı",
        "asistan_kapat": "✕ Asistanı Kapat",
        "footer_haklar": "© 2026 Grand Horizon Resort & Spa. Tüm hakları saklıdır.",
        "kampanyalar_ust": "✦  GRAND HORIZON AYRICALIKLARI",
        "kampanyalar_baslik": "Kampanyalar & Özel Fırsatlar",
        "kampanyalar_alt": "Grand Horizon Resort & Spa konaklamalarınıza özel avantajlı paketleri keşfedin.",
        "kampanya_incele": "Fırsatı İncele / Oda Ara",
        "musteri_portal": "✦  MİSAFİR PORTALI",
        "musteri_hesabi": "Müşteri Hesabı",
        "musteri_hesap_alt": "Rezervasyon yapmak ve rezervasyonlarınızı yönetmek için giriş yapın veya yeni hesap oluşturun.",
        "ana_sayfaya_don": "← Ana Sayfaya Dön",
        "giris_yap": "Giriş Yap",
        "kayit_ol": "Kayıt Ol",
        "hesap_olustur": "Hesap Oluştur",
        "admin_yonetim": "✦  GRAND HORIZON YÖNETİM",
        "admin_giris": "Yönetici Girişi",
        "admin_alt": "Yönetim paneline erişmek için yetkili bilgilerinizi girin.",
        "admin_kullanici": "Kullanıcı Adı",
        "admin_sifre": "Şifre",
        "sifre_tekrar": "Şifre (Tekrar)",
        "admin_panel_baslik": "Yönetim Paneli",
        "admin_menu_ozet": "Genel Özet",
        "admin_menu_odalar": "Oda Yönetimi",
        "admin_menu_rezervasyonlar": "Rezervasyonlar",
        "admin_menu_musteriler": "Müşteriler",
        "admin_menu_doluluk": "Doluluk Durumu",
        "admin_menu_istatistik": "Gelir & İstatistik",
        "admin_cikis": "Çıkış Yap",
        "sorgu_giris_uyari": "Kendi rezervasyonlarınızı görüntülemek ve yönetmek için giriş yapın.",
        "sorgu_baslik": "Hesabınıza Ait Rezervasyonlar",
        "sorgu_yenile": "Yenile",
        "sorgu_iptal": "Seçili Rezervasyonu İptal Et",
        "sorgu_no_etiket": "Rezervasyon No ile Sorgula:",
        "sorgu_no_btn": "Sorgula",
        "odalar_filtre": "Oda Tipi Filtresi:",
        "tumu": "Tümü",
        "tum_odalar_sec_bilgi": "Soldaki listeden bir oda seçin.",
        "tum_odalar_bilgi": "Oda {no} - {tip}\nKapasite: {kapasite} kişi\nGecelik Fiyat: {fiyat}",
        "ana_ekran_alt": "Online Otel Rezervasyon ve Yönetim Sistemi",
        "ana_ekran_musteri": "Müşteri Rezervasyon Portalı",
        "ana_ekran_admin": "Yönetici Paneli Girişi",
        "3d_genel": "Grand Horizon Resort  •  Genel Görünüm",
        "3d_kat_plani": "{kat}. Kat Planı  •  {giris} → {cikis}  •  {kisi} Kişi",
        "3d_oda_detay": "Oda {no}  •  {tip}  •  {kisi} Kişi  •  {fiyat}/gece",
        "3d_musait": "MÜSAİT",
        "3d_dolu": "DOLU",
        "3d_max": "MAX {k}K",
        "sorgu_sutun_no": "Rez No",
        "sorgu_sutun_oda": "Oda",
        "sorgu_sutun_giris": "Giriş",
        "sorgu_sutun_cikis": "Çıkış",
        "sorgu_sutun_gece": "Gece",
        "sorgu_sutun_toplam": "Toplam",
        "sorgu_sutun_durum": "Durum",
        "odalar_sutun_no": "Oda No",
        "odalar_sutun_tip": "Oda Tipi",
        "odalar_sutun_kapasite": "Kapasite",
        "odalar_sutun_fiyat": "Gecelik Fiyat",
    },
    "en": {
        "pencere_baslik": "Grand Horizon Resort & Spa — Online Reservation",
        "nav_kampanyalar": "Campaigns",
        "nav_giris": "Sign In",
        "nav_kayit": "Sign Up",
        "nav_sorgu": "My Bookings",
        "nav_cikis": "Sign Out",
        "nav_admin": "Admin Login",
        "nav_gece": "Night Mode",
        "nav_gunduz": "Day Mode",
        "nav_ayarlar_ipucu": "Preferences",
        "hero_baslik": "An Exclusive Escape by the Sea",
        "hero_alt": "Private beach, infinity pool and instant room selection with our 3D floor plan",
        "arama_baslik": "Your Stay Awaits at Grand Horizon Resort & Spa",
        "arama_alt": "Instant room selection with 3D floor plan",
        "giris_tarihi": "CHECK-IN",
        "cikis_tarihi": "CHECK-OUT",
        "kisi_sayisi": "GUESTS",
        "gece_tek": "{n} Night",
        "gece_cogul": "{n} Nights",
        "tarih_gecersiz": "Invalid date",
        "oda_bul": "Find Rooms",
        "sekme_rez": "Room Selection & 3D Plan",
        "sekme_sorgu": "My Bookings",
        "sekme_odalar": "All Rooms",
        "paneli_gizle": "Hide Panel ▲",
        "kapat": "Close",
        "ozet_bos": "Use the 'Find Rooms' button above to search available rooms.",
        "ozet_arama": "{giris} → {cikis} ({gece} nights)  •  {kisi} Guests  •  {sayi} rooms available",
        "kat_plani_bilgi": "3D Floor Plan: Click an available (green/gold) room to select",
        "oda_secilmedi": "No room selected yet",
        "oda_sec_ipucu": "Select an available room from the floor plan on the left",
        "oda_degistir": "Change Room",
        "rez_bilgileri": "Guest Details",
        "ad": "First Name",
        "soyad": "Last Name",
        "telefon": "Phone",
        "hesap_giris_uyari": "Sign in to complete your booking. Your details will be filled automatically.",
        "hesap_giris_btn": "Sign In / Up →",
        "hesap_aktif_bilgi": "Signed in as: {ad}",
        "rez_tamamla": "Complete Reservation",
        "secili_oda_yok": "No Room Selected",
        "secili_oda_yok_mesaj": "Please select an available room from the 3D floor plan on the left.",
        "giris_gerekli": "Sign In Required",
        "giris_gerekli_mesaj": "You need to sign in with your guest account to book a room.\n\nWould you like to go to the Sign In / Sign Up page?",
        "rez_ozet_oda": "Room {no} • {tip}",
        "rez_ozet_detay": "{giris} → {cikis} ({gece} nights) • Total: {toplam}",
        "temalar_baslik": "Hotel Themes & Privileges",
        "temalar_alt": "Curated experiences that make your stay at Grand Horizon Resort & Spa unforgettable",
        "tema_cta_suit": "Explore Suite Rooms",
        "tema_cta_aile": "Explore Family Rooms",
        "tema_cta_kampanya": "View Campaigns",
        "tema_cta_ara": "Search Rooms for This Experience",
        "yorumlar_baslik": "Guest Experiences & Reviews",
        "yorumlar_alt": "Real stay stories and ratings from Grand Horizon Resort & Spa guests",
        "yorum_yaz_btn": "+ Write a Review",
        "yorum_form_baslik": "Share Your Stay Experience",
        "yorum_form_alt": "Leave a verified guest review for your completed stay",
        "yorum_ad_soyad": "FULL NAME",
        "yorum_oda_tur": "ROOM TYPE STAYED",
        "yorum_puan": "RATING (OUT OF 5 STARS)",
        "yorum_metin": "YOUR REVIEW",
        "yorum_yayinla": "Publish Review",
        "yorum_vazgec": "Cancel",
        "yorum_dogrulanmis": "Verified Guest",
        "yorum_basarili_baslik": "Review Published",
        "yorum_basarili_mesaj": "Thank you! Your review has been saved and added to our guest reviews.",
        "yorum_hata_baslik": "Could Not Submit Review",
        "yorum_bos_liste": "No guest reviews have been published yet.",
        "sss_baslik": "Frequently Asked Questions",
        "sss_alt": "Quick answers about booking, room categories and resort amenities",
        "asistan_ac": "✦ Hotel Assistant",
        "asistan_kapat": "✕ Close Assistant",
        "footer_haklar": "© 2026 Grand Horizon Resort & Spa. All rights reserved.",
        "kampanyalar_ust": "✦  GRAND HORIZON PRIVILEGES",
        "kampanyalar_baslik": "Campaigns & Special Offers",
        "kampanyalar_alt": "Discover seasonal packages crafted for your stay at Grand Horizon Resort & Spa.",
        "kampanya_incele": "Explore Offer / Find Rooms",
        "musteri_portal": "✦  GUEST PORTAL",
        "musteri_hesabi": "Guest Account",
        "musteri_hesap_alt": "Sign in or create an account to book rooms and manage your reservations.",
        "ana_sayfaya_don": "← Back to Home",
        "giris_yap": "Sign In",
        "kayit_ol": "Sign Up",
        "hesap_olustur": "Create Account",
        "admin_yonetim": "✦  GRAND HORIZON MANAGEMENT",
        "admin_giris": "Admin Login",
        "admin_alt": "Enter your administrator credentials to access the management dashboard.",
        "admin_kullanici": "Username",
        "admin_sifre": "Password",
        "sifre_tekrar": "Confirm Password",
        "admin_panel_baslik": "Management Panel",
        "admin_menu_ozet": "Overview",
        "admin_menu_odalar": "Room Management",
        "admin_menu_rezervasyonlar": "Reservations",
        "admin_menu_musteriler": "Guests",
        "admin_menu_doluluk": "Occupancy",
        "admin_menu_istatistik": "Revenue & Stats",
        "admin_cikis": "Sign Out",
        "sorgu_giris_uyari": "Sign in to view and manage your reservations.",
        "sorgu_baslik": "Your Account Reservations",
        "sorgu_yenile": "Refresh",
        "sorgu_iptal": "Cancel Selected Booking",
        "sorgu_no_etiket": "Search by Booking No:",
        "sorgu_no_btn": "Search",
        "odalar_filtre": "Room Type Filter:",
        "tumu": "All",
        "tum_odalar_sec_bilgi": "Select a room from the list on the left.",
        "tum_odalar_bilgi": "Room {no} - {tip}\nCapacity: {kapasite} guests\nNightly Rate: {fiyat}",
        "ana_ekran_alt": "Online Hotel Reservation & Management System",
        "ana_ekran_musteri": "Guest Reservation Portal",
        "ana_ekran_admin": "Admin Panel Login",
        "3d_genel": "Grand Horizon Resort  •  Overview",
        "3d_kat_plani": "Floor {kat} Plan  •  {giris} → {cikis}  •  {kisi} Guests",
        "3d_oda_detay": "Room {no}  •  {tip}  •  {kisi} Guests  •  {fiyat}/night",
        "3d_musait": "AVAILABLE",
        "3d_dolu": "BOOKED",
        "3d_max": "MAX {k}G",
        "sorgu_sutun_no": "Booking No",
        "sorgu_sutun_oda": "Room",
        "sorgu_sutun_giris": "Check-in",
        "sorgu_sutun_cikis": "Check-out",
        "sorgu_sutun_gece": "Nights",
        "sorgu_sutun_toplam": "Total",
        "sorgu_sutun_durum": "Status",
        "odalar_sutun_no": "Room No",
        "odalar_sutun_tip": "Room Type",
        "odalar_sutun_kapasite": "Capacity",
        "odalar_sutun_fiyat": "Nightly Rate",
    },
}

TEMALAR_CEVIRI = {
    "en": {
        "plaj": ("Beachfront\nAccess", "Private blue-flag sandy beach, wooden pier and dedicated cabanas for all-day seaside relaxation."),
        "havuz": ("Infinity\nPool", "Heated infinity pool overlooking the Mediterranean horizon with a tranquil sun terrace."),
        "spa": ("Spa &\nWellness", "Traditional Turkish hammam, sauna, steam room and signature aromatherapy rituals."),
        "balayi": ("Honeymoon\nSuites", "Panoramic sea-view suites with bespoke welcome treats and romantic evening details."),
        "aile": ("Family\nFriendly", "Spacious family suites, safe kids' pool and thoughtful amenities for guests of all ages."),
        "gurme": ("Gourmet\nDining", "Seasonal Aegean & Mediterranean cuisine, fresh seafood and curated buffet selections."),
        "teras": ("Panoramic\nTerrace", "Signature cocktails and serene lounge ambiance overlooking uninterrupted sunset sea views."),
        "doga": ("Nature &\nSerenity", "Walking trails shaded by olive and pine trees with peaceful garden corners."),
        "erken": ("Early\nBooking", "Exclusive seasonal savings for guests planning their getaway ahead of time."),
        "concierge": ("24/7\nConcierge", "Private airport transfers, yacht charters and round-the-clock personalized assistance."),
    }
}

SSS_EN = [
    (
        "How can I book a room at Grand Horizon Resort & Spa?",
        "Choose your check-in and check-out dates and guest count in the search card above, then click 'Find Rooms'. Use the interactive 3D floor plan to pick an available room and complete your reservation with your guest account.",
    ),
    (
        "What are the check-in and check-out times?",
        "Standard check-in starts at 14:00 and check-out is by 12:00. Please contact our 24/7 reception for early check-in or late check-out requests.",
    ),
    (
        "Can I cancel my reservation for free?",
        "Yes. Open the 'My Bookings' tab while signed in to cancel any active reservation whose check-out date has not passed yet with a single click.",
    ),
    (
        "How many active reservations can one account hold?",
        f"To ensure fair availability for all guests, each guest account may hold up to {config.HESAP_BASINA_AKTIF_REZ_SINIRI} active reservations at the same time.",
    ),
    (
        "What room types and capacities are available?",
        "We offer Single, Double, Family and Suite rooms with varied views and capacities. Check nightly rates and room photos in the 'All Rooms' tab.",
    ),
    (
        "Are spa, private beach and airport transfers available?",
        "Our blue-flag private beach, heated infinity pool, Spa & Wellness center and gourmet restaurant are included in your resort experience. Private transfers and boat tours are arranged by our 24/7 Concierge.",
    ),
    (
        "How are my account credentials and bookings protected?",
        "Account passwords are stored using salted cryptographic hashing, and bookings can only be viewed or managed within the authenticated owner's session.",
    ),
]


def aktif_dil():
    """Geçerli arayüz dil kodunu ('tr' veya 'en') döndürür."""
    return _AKTIF_DIL


def dil_uygula(dil):
    """Aktif dili 'tr' veya 'en' olarak günceller."""
    global _AKTIF_DIL
    _AKTIF_DIL = "en" if str(dil).lower().startswith("en") else "tr"
    return _AKTIF_DIL


def t(anahtar, **kwargs):
    """Aktif dile göre arayüz metnini döndürür."""
    sozluk = METINLER.get(_AKTIF_DIL, METINLER["tr"])
    metin = sozluk.get(anahtar, METINLER["tr"].get(anahtar, anahtar))
    return metin.format(**kwargs) if kwargs else metin


def oda_tipi_metni(tip):
    """Oda tipini aktif dilde döndürür (dosyada her zaman Türkçe saklanır)."""
    if _AKTIF_DIL == "en":
        return ODA_TIPI_EN.get(tip, tip)
    return tip


def durum_metni(durum):
    """Rezervasyon durumunu (Aktif/İptal) aktif dilde döndürür."""
    if _AKTIF_DIL == "en":
        return DURUM_EN.get(durum, durum)
    return durum


def ay_adlari():
    return AY_ADLARI.get(_AKTIF_DIL, AY_ADLARI["tr"])


def gun_kisa_adlari():
    return GUN_KISA.get(_AKTIF_DIL, GUN_KISA["tr"])


def tarih_uzun_formatla(tarih_str):
    """'YYYY-MM-DD' tarihini aktif dile uygun okunur biçime çevirir."""
    metin = str(tarih_str or "").strip()
    parcalar = metin.split("-")
    if len(parcalar) == 3 and all(p.isdigit() for p in parcalar):
        yil, ay, gun = int(parcalar[0]), int(parcalar[1]), int(parcalar[2])
        if 1 <= ay <= 12:
            if _AKTIF_DIL == "en":
                return f"{gun} {AY_KISA_EN[ay]} {yil}"
            return f"{gun} {AY_ADLARI['tr'][ay]} {yil}"
    return metin
