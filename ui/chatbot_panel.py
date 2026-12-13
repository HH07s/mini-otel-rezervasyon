import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk

import chatbot
from ui.ortak import FONT_ALT_BASLIK, FONT_KALIN, FONT_KUCUK, FONT_NORMAL, RENK


class ChatbotPanel(tk.Frame):
    """Müşteri paneline entegre sade Yapay Zekâ Asistanı ve İletişim Formu.

    Not: Linux Tk 8.6 (libtk8.6 8.6.12 + libxft2 2.3.4) uyumluluğu için tk.Text ve
    4-byte renkli emoji kullanılmaz; mesajlar kaydırılabilir Canvas + Label baloncukları
    ile gösterilir ve arka plan thread sonuçları Queue üzerinden ana thread'de işlenir.
    """

    def __init__(self, ebeveyn, otel=None, on_kapat=None):
        super().__init__(
            ebeveyn,
            bg=RENK["beyaz"],
            highlightbackground=RENK["altin"],
            highlightthickness=2,
        )
        self.otel = otel
        self.on_kapat = on_kapat
        self._bekliyor = False
        self._kayit_suruyor = False
        self._form_acik = False
        self._kuyruk = queue.Queue()
        self._poll_id = None
        self._mesaj_etiketleri = []

        self._build_ui()
        self.bind("<Destroy>", self._on_destroy)
        self._mesaj_ekle(
            "Asistan",
            "Merhaba! Otelimizdeki odalar, fiyatlar, giriş-çıkış saatleri, iptal şartları, "
            "evcil hayvan ve ödeme seçenekleri hakkında sorularınızı yanıtlayabilirim.\n"
            "Not: Kesin rezervasyon işlemleri sayfadaki Rezervasyon bölümünden yapılır.",
            kullanici_mi=False,
        )

    def _build_ui(self):
        # Üst başlık çubuğu
        ust = tk.Frame(self, bg=RENK["koyu_bg"], padx=10, pady=8)
        ust.pack(fill=tk.X)

        tk.Label(
            ust,
            text="✦ Otel Asistanı",
            bg=RENK["koyu_bg"],
            fg=RENK["altin_parlak"],
            font=FONT_ALT_BASLIK,
        ).pack(side=tk.LEFT)

        tk.Button(
            ust,
            text="✕",
            command=self._kapat,
            bg=RENK["panel_bg"],
            fg="#E2E8F0",
            relief=tk.FLAT,
            padx=8,
            cursor="hand2",
        ).pack(side=tk.RIGHT)

        self.btn_form = tk.Button(
            ust,
            text="İletişim Bırak",
            command=self._form_ac_kapat,
            bg=RENK["altin"],
            fg=RENK["koyu_bg"],
            relief=tk.FLAT,
            padx=10,
            pady=2,
            font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        )
        self.btn_form.pack(side=tk.RIGHT, padx=(0, 6))

        if not chatbot.hazir_mi():
            tk.Label(
                self,
                text="Not: .env dosyasında GOOGLE_API_KEY / GEMINI_API_KEY tanımlı değil.",
                bg="#FEF3C7",
                fg="#92400E",
                font=("Segoe UI", 8),
                pady=4,
            ).pack(fill=tk.X)

        # Sohbet alanı (tk.Text yerine güvenli Canvas + Frame baloncuk listesi)
        self.sohbet_frame = tk.Frame(self, bg=RENK["beyaz"])
        self.sohbet_frame.pack(fill=tk.BOTH, expand=True)

        liste_kutu = tk.Frame(self.sohbet_frame, bg=RENK["acik_bg"])
        liste_kutu.pack(fill=tk.BOTH, expand=True, padx=8, pady=(8, 4))

        self.sohbet_canvas = tk.Canvas(
            liste_kutu,
            bg=RENK["acik_bg"],
            highlightthickness=0,
            bd=0,
        )
        kaydirma = ttk.Scrollbar(liste_kutu, orient=tk.VERTICAL, command=self.sohbet_canvas.yview)
        self.sohbet_canvas.configure(yscrollcommand=kaydirma.set)
        self.sohbet_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        kaydirma.pack(side=tk.RIGHT, fill=tk.Y)

        self.mesajlar_frame = tk.Frame(self.sohbet_canvas, bg=RENK["acik_bg"])
        self._canvas_win = self.sohbet_canvas.create_window(
            (0, 0), window=self.mesajlar_frame, anchor="nw"
        )
        self.mesajlar_frame.bind("<Configure>", self._on_mesajlar_configure)
        self.sohbet_canvas.bind("<Configure>", self._on_canvas_configure)

        self.durum_lbl = tk.Label(
            self.sohbet_frame,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=("Segoe UI", 8, "italic"),
            anchor="w",
            padx=10,
        )
        self.durum_lbl.pack(fill=tk.X)

        alt = tk.Frame(self.sohbet_frame, bg=RENK["beyaz"], padx=8, pady=8)
        alt.pack(fill=tk.X)

        self.girdi = tk.Entry(alt, font=FONT_NORMAL, relief=tk.SOLID, bd=1)
        self.girdi.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5, padx=(0, 6))
        self.girdi.bind("<Return>", lambda _e: self._gonder())

        self.btn_gonder = tk.Button(
            alt,
            text="Gönder",
            command=self._gonder,
            bg=RENK["panel_bg"],
            fg=RENK["beyaz"],
            relief=tk.FLAT,
            padx=14,
            pady=6,
            font=FONT_KALIN,
            cursor="hand2",
        )
        self.btn_gonder.pack(side=tk.RIGHT)

        # Basit iletişim formu (başlangıçta gizli)
        self.form_frame = tk.Frame(self, bg=RENK["beyaz"], padx=12, pady=10)
        self._build_iletisim_formu(self.form_frame)

    def _build_iletisim_formu(self, ebeveyn):
        tk.Label(
            ebeveyn,
            text="Geri Dönüş İçin İletişim Bilgileri",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_KALIN,
        ).pack(anchor="w", pady=(0, 8))

        self.ad_entry = self._alan_ekle(ebeveyn, "Ad")
        self.soyad_entry = self._alan_ekle(ebeveyn, "Soyad")
        self.tel_entry = self._alan_ekle(ebeveyn, "Telefon (05xx...)")
        self.ozet_entry = self._alan_ekle(ebeveyn, "Talep Özeti (kısaca yazın)")

        self.onay_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            ebeveyn,
            text="İletişim bilgilerimin kaydedilmesine ve yetkili personele\niletilmesine açıkça onay veriyorum.",
            variable=self.onay_var,
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            justify=tk.LEFT,
            anchor="w",
            font=("Segoe UI", 8),
        ).pack(fill=tk.X, pady=(10, 10))

        self.btn_kaydet = tk.Button(
            ebeveyn,
            text="Kaydet ve Gönder",
            command=self._musteri_bilgisi_gonder,
            bg="#0F766E",
            fg=RENK["beyaz"],
            relief=tk.FLAT,
            pady=8,
            font=FONT_KALIN,
            cursor="hand2",
        )
        self.btn_kaydet.pack(fill=tk.X)

    def _alan_ekle(self, ebeveyn, etiket):
        tk.Label(ebeveyn, text=etiket, bg=RENK["beyaz"], fg=RENK["ikincil"], font=FONT_KUCUK).pack(
            anchor="w", pady=(4, 2)
        )
        entry = tk.Entry(ebeveyn, font=FONT_NORMAL, relief=tk.SOLID, bd=1)
        entry.pack(fill=tk.X, ipady=4)
        return entry

    def _on_mesajlar_configure(self, _event=None):
        self.sohbet_canvas.configure(scrollregion=self.sohbet_canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.sohbet_canvas.itemconfigure(self._canvas_win, width=event.width)
        wrap = max(180, event.width - 42)
        for lbl in self._mesaj_etiketleri:
            if lbl.winfo_exists():
                lbl.configure(wraplength=wrap)

    def kaydir(self, birim):
        """Müşteri paneli mousewheel olayından sohbet geçmişini kaydırır."""
        if not self._form_acik and self.sohbet_canvas.winfo_exists():
            self.sohbet_canvas.yview_scroll(birim, "units")

    def odaklan(self):
        if not self._form_acik and self.girdi.winfo_exists():
            self.girdi.focus_set()

    def _kapat(self):
        if self.on_kapat:
            self.on_kapat()

    def _on_destroy(self, event):
        if event.widget is self and self._poll_id is not None:
            try:
                self.after_cancel(self._poll_id)
            except tk.TclError:
                pass
            self._poll_id = None

    def _form_ac_kapat(self):
        self._form_acik = not self._form_acik
        if self._form_acik:
            self.sohbet_frame.pack_forget()
            self.form_frame.pack(fill=tk.BOTH, expand=True)
            self.btn_form.config(text="Sohbete Dön")
        else:
            self.form_frame.pack_forget()
            self.sohbet_frame.pack(fill=tk.BOTH, expand=True)
            self.btn_form.config(text="İletişim Bırak")

    def _mesaj_ekle(self, gonderen, metin, kullanici_mi=False):
        kutu_bg = "#E6F4F1" if kullanici_mi else RENK["beyaz"]
        baslik_renk = "#0F766E" if kullanici_mi else "#92400E"
        kenar = "#99F6E4" if kullanici_mi else RENK["kenarlik"]

        kart = tk.Frame(
            self.mesajlar_frame,
            bg=kutu_bg,
            highlightbackground=kenar,
            highlightthickness=1,
            padx=10,
            pady=7,
        )
        kart.pack(fill=tk.X, padx=6, pady=4)

        tk.Label(
            kart,
            text=gonderen,
            bg=kutu_bg,
            fg=baslik_renk,
            font=FONT_KALIN,
            anchor="w",
        ).pack(fill=tk.X)

        wrap = max(180, self.sohbet_canvas.winfo_width() - 42)
        if wrap < 220:
            wrap = 340
        icerik_lbl = tk.Label(
            kart,
            text=metin,
            bg=kutu_bg,
            fg=RENK["metin"],
            font=FONT_NORMAL,
            justify=tk.LEFT,
            anchor="w",
            wraplength=wrap,
        )
        icerik_lbl.pack(fill=tk.X, pady=(2, 0))
        self._mesaj_etiketleri.append(icerik_lbl)

        self.sohbet_canvas.update_idletasks()
        self.sohbet_canvas.configure(scrollregion=self.sohbet_canvas.bbox("all"))
        self.sohbet_canvas.yview_moveto(1.0)

    # ------------------------------------------------------------------
    # Thread-Güvenli Kuyruk Döngüsü (Worker thread'ler asla Tkinter çağırmaz)
    # ------------------------------------------------------------------
    def _kuyruk_dinle_baslat(self):
        if self._poll_id is None and self.winfo_exists():
            self._poll_id = self.after(50, self._kuyruk_kontrol)

    def _kuyruk_kontrol(self):
        self._poll_id = None
        if not self.winfo_exists():
            return

        while True:
            try:
                tip, veri = self._kuyruk.get_nowait()
            except queue.Empty:
                break

            if tip == "cevap":
                self._cevap_goster(veri)
            elif tip == "kayit_ok":
                self._kayit_basarili(veri)
            elif tip == "kayit_hata":
                self._kayit_hatali(veri)

        if self.winfo_exists() and (self._bekliyor or self._kayit_suruyor):
            self._poll_id = self.after(50, self._kuyruk_kontrol)

    def _gonder(self):
        if self._bekliyor:
            return
        soru = self.girdi.get().strip()
        if not soru:
            return

        self.girdi.delete(0, tk.END)
        self._mesaj_ekle("Siz", soru, kullanici_mi=True)
        self._bekliyor = True
        self.btn_gonder.config(state=tk.DISABLED)
        self.durum_lbl.config(text="Asistan yanıt hazırlıyor...")
        self._kuyruk_dinle_baslat()

        def calistir():
            cevap = chatbot.soru_sor(soru, otel=self.otel)
            self._kuyruk.put(("cevap", cevap))

        threading.Thread(target=calistir, daemon=True).start()

    def _cevap_goster(self, cevap):
        if not self.winfo_exists():
            return
        self._mesaj_ekle("Asistan", cevap, kullanici_mi=False)
        self.durum_lbl.config(text="")
        self.btn_gonder.config(state=tk.NORMAL)
        self._bekliyor = False

    def _musteri_bilgisi_gonder(self):
        if self._kayit_suruyor:
            return
        if not self.onay_var.get():
            messagebox.showwarning("Onay Gerekli", "Lütfen önce iletişim kaydı onay kutusunu işaretleyin.")
            return

        ad = self.ad_entry.get()
        soyad = self.soyad_entry.get()
        telefon = self.tel_entry.get()
        ozet = self.ozet_entry.get().strip()

        self._kayit_suruyor = True
        self.btn_kaydet.config(state=tk.DISABLED, text="Gönderiliyor...")
        self._kuyruk_dinle_baslat()

        def calistir():
            try:
                sonuc = chatbot.musteri_kaydet(ad, soyad, telefon, ozet, onay=True)
                self._kuyruk.put(("kayit_ok", sonuc))
            except Exception as exc:
                self._kuyruk.put(("kayit_hata", str(exc)))

        threading.Thread(target=calistir, daemon=True).start()

    def _kayit_basarili(self, sonuc):
        self._kayit_suruyor = False
        if not self.winfo_exists():
            return
        self.btn_kaydet.config(state=tk.NORMAL, text="Kaydet ve Gönder")
        self.ad_entry.delete(0, tk.END)
        self.soyad_entry.delete(0, tk.END)
        self.tel_entry.delete(0, tk.END)
        self.ozet_entry.delete(0, tk.END)
        self.onay_var.set(False)

        mesaj = f"Talebiniz kaydedildi.\n{sonuc['telegram_mesaj']}"
        messagebox.showinfo("Kayıt Tamamlandı", mesaj)
        if not self.winfo_exists():
            return
        self._form_ac_kapat()
        self._mesaj_ekle("Asistan", mesaj, kullanici_mi=False)

    def _kayit_hatali(self, hata_mesaji):
        self._kayit_suruyor = False
        if not self.winfo_exists():
            return
        self.btn_kaydet.config(state=tk.NORMAL, text="Kaydet ve Gönder")
        messagebox.showerror("Kayıt Hatası", hata_mesaji)
