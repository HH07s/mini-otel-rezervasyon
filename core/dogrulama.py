import math
from datetime import datetime

import config
from core.hatalar import DogrulamaHatasi


def bos_olmayan(metin, alan_adi="Alan"):
    """Metnin başındaki ve sonundaki boşlukları temizler; boşsa DogrulamaHatasi fırlatır."""
    if metin is None or not isinstance(metin, str):
        raise DogrulamaHatasi(f"{alan_adi} boş bırakılamaz.")
    temiz = metin.strip()
    if not temiz:
        raise DogrulamaHatasi(f"{alan_adi} boş bırakılamaz.")
    return temiz


def tarih_coz(metin):
    """'GG.AA.YYYY' formatındaki metni datetime.date nesnesine çevirir."""
    temiz = bos_olmayan(metin, "Tarih")
    try:
        return datetime.strptime(temiz, config.EKRAN_TARIH_FORMATI).date()
    except ValueError:
        raise DogrulamaHatasi(
            f"Geçersiz tarih: '{temiz}'. Lütfen GG.AA.YYYY formatında girin (örn. 10.11.2026)."
        )


def pozitif_tamsayi(metin, alan_adi="Değer"):
    """Metni veya sayıyı 0'dan büyük tam sayıya (int) çevirir."""
    if isinstance(metin, (bool, float)) or metin is None:
        raise DogrulamaHatasi(f"{alan_adi} pozitif bir tam sayı olmalıdır.")
    temiz = metin.strip() if isinstance(metin, str) else str(metin).strip()
    if not temiz:
        raise DogrulamaHatasi(f"{alan_adi} boş bırakılamaz.")
    try:
        deger = int(temiz)
    except (ValueError, TypeError):
        raise DogrulamaHatasi(f"{alan_adi} geçerli bir tam sayı olmalıdır.")
    if deger <= 0:
        raise DogrulamaHatasi(f"{alan_adi} 0'dan büyük bir tam sayı olmalıdır.")
    return deger


def pozitif_sayi(metin, alan_adi="Değer"):
    """Metni veya sayıyı 0'dan büyük ondalıklı sayıya (float) çevirir."""
    if isinstance(metin, bool) or metin is None:
        raise DogrulamaHatasi(f"{alan_adi} 0'dan büyük bir sayı olmalıdır.")
    temiz = metin.strip() if isinstance(metin, str) else str(metin).strip()
    if not temiz:
        raise DogrulamaHatasi(f"{alan_adi} boş bırakılamaz.")
    try:
        deger = float(temiz.replace(",", "."))
    except (ValueError, TypeError):
        raise DogrulamaHatasi(f"{alan_adi} geçerli bir sayı olmalıdır.")
    if not math.isfinite(deger) or deger <= 0:
        raise DogrulamaHatasi(f"{alan_adi} 0'dan büyük bir sayı olmalıdır.")
    return deger


def telefon_dogrula(metin):
    """Telefon numarasının yalnızca rakamlardan oluştuğunu ve 10-11 hane olduğunu doğrular."""
    temiz = bos_olmayan(metin, "Telefon numarası")
    if not (temiz.isascii() and temiz.isdigit()):
        raise DogrulamaHatasi("Telefon numarası yalnızca rakamlardan oluşmalıdır.")
    if not (10 <= len(temiz) <= 11):
        raise DogrulamaHatasi("Telefon numarası 10 veya 11 haneli olmalıdır (örn. 05321234567).")
    return temiz


def ad_dogrula(metin, alan_adi="Ad / Soyad"):
    """Ad veya soyadın boş olmadığını ve rakam içermediğini doğrular."""
    temiz = bos_olmayan(metin, alan_adi)
    if any(karakter.isdigit() for karakter in temiz):
        raise DogrulamaHatasi(f"{alan_adi} rakam içeremez.")
    if not any(karakter.isalpha() for karakter in temiz):
        raise DogrulamaHatasi(f"{alan_adi} geçerli harfler içermelidir.")
    return temiz
