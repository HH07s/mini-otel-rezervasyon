"""Rezervasyon ekranındaki etkileşimli 3D otel görünümü (HotelViewport3D).

Ek kütüphane kullanılmadan, yalnızca Tkinter Canvas üzerinde çizilir: 3D noktalar kamera
açısına göre 2D ekrana izdüşürülür ve yüzeyler uzaktan yakına sıralanarak boyanır.
Üç görünüm vardır: otelin dış görünümü, kuş bakışı kat planı (müsait odalar seçilebilir)
ve tek odanın iç mekânı.
"""

import math
import time
import tkinter as tk
from datetime import date, timedelta

from ui.ortak import RENK, Buton, oda_tipi_metni, para_formatla, t, touchpad_dy

# 3D sahne renk paleti (altın, mermer ve doğal tonlar)
PALET = {
    "wall": "#F4F1EC",
    "exterior_wall": "#DFDBD3",
    "wall_cut": "#7A828C",
    "floor_a": "#E7E2DA",
    "floor_b": "#DBD4CA",
    "marble_a": "#EFECE6",
    "marble_b": "#DDD7CD",
    "deck_a": "#9E8468",
    "deck_b": "#91775C",
    "rug_outer": "#D8CEC0",
    "rug_inner": "#B59C7A",
    "wood": "#5B402D",
    "wood_dark": "#362418",
    "headboard": "#343E4B",
    "duvet": "#FCFAF6",
    "runner": "#8C3B4A",
    "chair": "#3B4A59",
    "curtain": "#DDD5C8",
    "metal": "#D4AF5A",
    "railing": "#2B323B",
    "corridor_a": "#E5DFD3",
    "corridor_carpet": "#7C2D36",
}

# Banyo ve balkon camı renkleri
BANYO_RENK = {
    "fayans_a": "#DCE6EC",
    "fayans_b": "#C9D6DE",
    "seramik": "#FAFAFA",
    "krom": "#B8C2CC",
    "cam": "#CFE8F7",
    "su": "#A9D6EE",
}


class HotelViewport3D(tk.Frame):
    """Yalnızca Tkinter Canvas ile çizilen, hazır poligon havuzu kullanan 3D otel görüntüleyici.

    Üç görünüm vardır; aralarında ileri ve geri yakınlaşma animasyonuyla geçilir:
    - "exterior"   : Geniş sahil/resort manzaralı büyütülmüş otel kompleksi
    - "floor_plan" : Kuş bakışı kat planı (kapılı odalar + asansör + sol kat butonları)
    - "room_detail": Seçilen tek odanın otomatik duvar kesitli 3D iç mekân modeli
    """

    def __init__(self, ebeveyn, otel, on_room_selected=None, on_mode_change=None, allow_exterior=True):
        """Kamera, ışık, sahne ve etkileşim durumlarını hazırlar; tuvali ve sahneleri kurar."""
        super().__init__(ebeveyn, bg="#0F172A")
        self.otel = otel
        self.on_room_selected = on_room_selected
        self.on_mode_change = on_mode_change
        self.allow_exterior = allow_exterior

        # Görünüm durumu
        self.mode = "exterior" if allow_exterior else "floor_plan"
        self.auto_rotate = True
        self.rot_speed = 0.0040
        self.dragging = False

        # Kat planı arama durumu
        self.active_floor = 1
        self.search_giris = date.today() + timedelta(days=1)
        self.search_cikis = date.today() + timedelta(days=3)
        self.search_kisi = 1
        self.selected_room = None
        self.detail_room = None
        self.can_return_floor_plan = False

        # Kamera durumu (Genel panorama başlangıcı)
        self.yaw = math.radians(-32)
        self.pitch = math.radians(24)
        self.zoom = 30.0
        self.fov = 760.0
        self.target_x = 0.0
        self.target_y = 2.6
        self.target_z = 0.0

        self.goal_yaw = self.yaw
        self.goal_pitch = self.pitch
        self.goal_zoom = self.zoom
        self.goal_tx = self.target_x
        self.goal_ty = self.target_y
        self.goal_tz = self.target_z
        self.camera_lerp_yaw = False
        self._transition = None
        self._last_room_coords = (0.0, 0.0)

        # Yönlü güneş ışığı
        lx, ly, lz = 0.40, 0.84, -0.36
        llen = math.sqrt(lx * lx + ly * ly + lz * lz)
        self.light_dir = (lx / llen, ly / llen, lz / llen)

        # Etkileşim değişkenleri
        self.width = 780
        self.height = 680
        self.last_mouse_x = None
        self.press_x = None
        self.press_y = None
        self.mouse_x = -999
        self.mouse_y = -999
        self.hovered_room_no = None

        # Dış sahne yapıları
        self.ext_hw = 5.3
        self.ext_hd = 3.0
        self.ext_kat_h = 1.45
        self.ext_ground_polys = []
        self.ext_floors = []
        self.ext_roof_faces = []
        self.ext_canopy_faces = []
        self.ext_side_buildings = []  # [{"cx":, "cz":, "x0":, "x1":, "z0":, "z1":, ...}]
        self.ext_props = []           # [(cx, cz, faces)]

        # Kat planı yapıları
        self.fp_base_faces = []
        self.fp_floor_polys = []
        self.fp_elevator_faces = []
        self.fp_elevator_label_pos = None
        self.fp_rooms = []

        # Oda detayı yapıları
        self.rm_rw = 6.2
        self.rm_rd = 5.2
        self.rm_rh = 2.8
        self.rm_wt = 0.22
        self.rm_slab_faces = []
        self.rm_floor_polys = []
        self.rm_wall_groups = {}
        self.rm_corner_pillars = {}
        self.rm_furniture = []
        self.rm_balcony_slab = []
        self.rm_balcony_floor = []
        self.rm_balcony_blocks = []
        self.rm_balcony_w = 0.0
        # Banyo bölme duvarları: kamera tarafına göre tam boy ya da alçak (kesit) çizilir
        self.rm_partitions = []
        # Odanın içindeki alan etiketleri: [(x, y, z, metin)]
        self.rm_labels = []

        # Havuzlar ve zamanlayıcılar
        self.poly_pool = []
        self.prev_drawn = 0
        self.label_pool = []
        self.prev_labels = 0
        self.room_hit_polys = []
        self.floor_buttons = {}
        self._anim_id = None
        self._running = False
        # Gereksiz çizimi atlamak için son çizilen karenin özeti
        self._son_imza = None
        self._son_cizim = 0.0
        self._son_fare = None

        self._build_layout()
        self._init_canvas_pools()
        if self.allow_exterior:
            self._build_exterior_scene()
            self._sync_mode_ui()
        else:
            self._apply_floor_plan_immediate(self.search_giris, self.search_cikis, self.search_kisi, kat=1)
        self._bind_events()
        self.baslat()

    # ------------------------------------------------------------------
    # Sade Arayüz ve Sol Kat Butonları
    # ------------------------------------------------------------------
    def _build_layout(self):
        """Sol kat seçim çubuğunu, 3D tuvali ve alt bilgi şeridini yerleştirir."""
        self.body = tk.Frame(self, bg="#0F172A")
        self.body.pack(fill=tk.BOTH, expand=True)

        # Sol kat seçim çubuğu (yalnızca floor_plan modunda görünür)
        self.floor_bar = tk.Frame(self.body, width=118, bg="#1E293B", padx=10, pady=12)
        self.floor_bar.pack_propagate(False)

        tk.Label(
            self.floor_bar,
            text="KATLAR",
            bg="#1E293B",
            fg=RENK["altin_parlak"],
            font=("Segoe UI", 9, "bold"),
        ).pack(pady=(0, 8))

        self.floor_btn_box = tk.Frame(self.floor_bar, bg="#1E293B")
        self.floor_btn_box.pack(fill=tk.X, anchor="n")

        lejant = tk.Frame(self.floor_bar, bg="#0F172A", padx=8, pady=8)
        lejant.pack(side=tk.BOTTOM, fill=tk.X)
        for renk, metin in (
            ("#10B981", "Müsait"),
            ("#DC2626", "Dolu"),
            ("#94A3B8", "Kapasite Dışı"),
        ):
            satir = tk.Frame(lejant, bg="#0F172A")
            satir.pack(fill=tk.X, pady=2)
            tk.Label(satir, bg=renk, width=2, height=1).pack(side=tk.LEFT, padx=(0, 6))
            tk.Label(satir, text=metin, bg="#0F172A", fg="#E2E8F0", font=("Segoe UI", 8)).pack(side=tk.LEFT)

        self._rebuild_floor_controls()

        self.canvas = tk.Canvas(
            self.body,
            width=self.width,
            height=self.height,
            bg="#BFE0F5",
            highlightthickness=0,
        )
        self.canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.btn_geri = Buton(
            self.canvas,
            text="← Otel Görünümü",
            command=self._geri_don,
            bg="#0F172A",
            fg="#F8FAFC",
            activebackground="#334155",
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )

    def _mevcut_katlar(self):
        katlar = sorted({max(1, oda.no // 100) for oda in self.otel.odalar})
        return katlar if katlar else [1]

    def _kat_tip_ozeti(self, kat):
        """Kattaki oda tiplerini kısa bir metin olarak döndürür (kat düğmelerinde gösterilir)."""
        tipler = [oda.tip for oda in self.otel.odalar if max(1, oda.no // 100) == kat]
        if not tipler:
            return ""
        en_sik = max(set(tipler), key=tipler.count)
        kisaltma = {
            "Tek Kişilik": "Tek",
            "Çift Kişilik": "Çift",
            "Aile Odası": "Aile",
            "Suit": "Suit",
        }
        return kisaltma.get(en_sik, en_sik)

    def _rebuild_floor_controls(self):
        """Oteldeki katlara göre sol taraftaki kat düğmelerini yeniden oluşturur."""
        for w in self.floor_btn_box.winfo_children():
            w.destroy()
        self.floor_buttons.clear()

        katlar = self._mevcut_katlar()
        en_ust = max(katlar)
        if self.active_floor not in katlar:
            self.active_floor = katlar[0]

        for k in reversed(katlar):
            ozet = self._kat_tip_ozeti(k)
            yildiz = " ★" if k == en_ust and k >= 4 else ""
            etiket = f"{k}. Kat{yildiz}\n{ozet}" if ozet else f"{k}. Kat{yildiz}"
            btn = Buton(
                self.floor_btn_box,
                text=etiket,
                command=lambda kat=k: self.set_floor(kat),
                bg="#334155",
                fg="#E2E8F0",
                relief=tk.FLAT,
                pady=8,
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            )
            btn.pack(fill=tk.X, pady=4)
            self.floor_buttons[k] = btn

        self._highlight_floor_controls()

    def _highlight_floor_controls(self):
        for k, btn in self.floor_buttons.items():
            if k == self.active_floor:
                btn.config(bg=RENK["altin"], fg="#0F172A")
            else:
                btn.config(bg="#334155", fg="#E2E8F0")

    def set_floor(self, kat):
        """Kat planında gösterilecek katı değiştirir."""
        katlar = self._mevcut_katlar()
        if kat not in katlar:
            kat = katlar[0]
        self.active_floor = kat
        self._highlight_floor_controls()
        if self.mode == "floor_plan":
            self._build_floor_plan_scene()
            self._render()

    def _init_canvas_pools(self):
        """Çizimde kullanılacak hazır poligon ve yazı nesnelerini oluşturur.

        Her karede yeni nesne oluşturmak yerine bu havuzdaki nesnelerin koordinatları
        güncellenir; böylece çizim çok daha hızlı olur.
        """
        self.horizon_rect = self.canvas.create_rectangle(
            0, self.height * 0.5, self.width, self.height,
            fill="#5B95B5", outline="", tags="bg_horizon"
        )
        self._grow_poly_pool(750)
        self._grow_label_pool(36)

        self.hud_bg = self.canvas.create_rectangle(
            12, 12, 420, 38, fill="#0F172A", outline="#334155", tags="hud"
        )
        self.hud_text = self.canvas.create_text(
            22, 25, text="", anchor="w", fill="#F8FAFC", font=("Segoe UI", 9, "bold"), tags="hud"
        )

        self.tip_bg = self.canvas.create_rectangle(
            0, 0, 10, 10, fill="#0F172A", outline=RENK["altin_parlak"], width=2, state="hidden", tags="hud"
        )
        self.tip_text = self.canvas.create_text(
            0, 0, text="", anchor="w", fill="#FEF3C7", font=("Segoe UI", 9, "bold"), state="hidden", tags="hud"
        )

    def _grow_poly_pool(self, target_size):
        while len(self.poly_pool) < target_size:
            pid = self.canvas.create_polygon(
                0, 0, 0, 0, 0, 0, fill="", outline="", state="hidden", tags="poly3d"
            )
            self.poly_pool.append(pid)
        self.canvas.tag_lower("bg_horizon")
        self.canvas.tag_raise("room_label")
        self.canvas.tag_raise("hud")

    def _grow_label_pool(self, target_size):
        """Yazı havuzu yetmezse yeni gizli yazı nesneleri ekler."""
        while len(self.label_pool) < target_size:
            lid = self.canvas.create_text(
                0,
                0,
                text="",
                justify=tk.CENTER,
                font=("Segoe UI", 8, "bold"),
                fill="#0F172A",
                state="hidden",
                tags="room_label",
            )
            self.label_pool.append(lid)
        self.canvas.tag_raise("hud")

    # ------------------------------------------------------------------
    # Görünümler arası geçişler (ileri/geri yakınlaşma animasyonu)
    # ------------------------------------------------------------------
    def _geri_don(self):
        if self.mode == "room_detail" and self.can_return_floor_plan:
            self.show_floor_plan(
                self.search_giris, self.search_cikis, self.search_kisi, self.active_floor, animate=True
            )
        else:
            self.show_exterior(animate=True)

    def _sync_mode_ui(self):
        """Aktif görünüme göre kat çubuğunu ve bilgi metinlerini gösterir ya da gizler."""
        if self.mode == "floor_plan":
            if not self.floor_bar.winfo_manager():
                self.floor_bar.pack(side=tk.LEFT, fill=tk.Y, before=self.canvas)
            self._rebuild_floor_controls()
            if self.allow_exterior:
                self.btn_geri.config(text="← Otel Görünümü", bg="#334155")
                self.btn_geri.place(relx=1.0, x=-14, y=12, anchor="ne")
            else:
                self.btn_geri.place_forget()
            self.canvas.configure(bg="#D6E6F2")
        elif self.mode == "room_detail":
            if self.floor_bar.winfo_manager():
                self.floor_bar.pack_forget()
            if self.can_return_floor_plan:
                self.btn_geri.config(text="← Kat Planına Dön", bg="#0284C7")
                self.btn_geri.place(relx=1.0, x=-14, y=12, anchor="ne")
            elif self.allow_exterior:
                self.btn_geri.config(text="← Otel Görünümü", bg="#334155")
                self.btn_geri.place(relx=1.0, x=-14, y=12, anchor="ne")
            else:
                self.btn_geri.place_forget()
            self.canvas.configure(bg="#D6E6F2")
        else:
            if self.floor_bar.winfo_manager():
                self.floor_bar.pack_forget()
            self.btn_geri.place_forget()
            self.canvas.configure(bg="#BFE0F5")

        if self.on_mode_change:
            self.on_mode_change(self.mode)

    def _apply_exterior_Immediate(self, from_kat=None):
        """Animasyonsuz olarak otelin dış görünümüne geçer."""
        self._transition = None
        self.mode = "exterior"
        self.hovered_room_no = None
        self.canvas.config(cursor="")
        self.canvas.itemconfigure(self.tip_bg, state="hidden")
        self.canvas.itemconfigure(self.tip_text, state="hidden")
        self._build_exterior_scene()

        if from_kat is not None:
            self.target_x = 0.0
            self.target_y = (from_kat - 0.5) * self.ext_kat_h
            self.target_z = 0.0
            self.zoom = 12.0
            self.pitch = math.radians(26)
        self.goal_tx = 0.0
        self.goal_ty = 2.6
        self.goal_tz = 0.0
        self.goal_pitch = math.radians(24)
        self.goal_zoom = 30.0
        self.auto_rotate = True
        self.camera_lerp_yaw = False
        self._sync_mode_ui()
        self._render()

    def _apply_floor_plan_immediate(self, giris, cikis, kisi, kat=None, from_exterior=False, from_room=False):
        """Animasyonsuz olarak verilen tarih ve kişi sayısı için kat planına geçer."""
        self._transition = None
        self.search_giris = giris
        self.search_cikis = cikis
        self.search_kisi = kisi
        self.can_return_floor_plan = True

        katlar = self._mevcut_katlar()
        if kat is not None and kat in katlar:
            self.active_floor = kat
        elif self.active_floor not in katlar:
            self.active_floor = katlar[0]

        self.mode = "floor_plan"
        self.hovered_room_no = None
        self.auto_rotate = False
        self._build_floor_plan_scene()

        if from_exterior:
            self.target_x = 0.0
            self.target_y = 0.45
            self.target_z = 0.0
            self.zoom = 12.2
            self.pitch = math.radians(52)
        elif from_room:
            rx, rz = self._last_room_coords
            self.target_x = rx * 0.45
            self.target_y = 0.45
            self.target_z = rz * 0.45
            self.zoom = 11.5
            self.pitch = math.radians(52)

        self.goal_tx = 0.0
        self.goal_ty = 0.45
        self.goal_tz = 0.0
        self.goal_yaw = math.radians(-10)
        self.goal_pitch = math.radians(62)
        self.goal_zoom = 18.2
        self.camera_lerp_yaw = True
        self._sync_mode_ui()
        self._render()

    def _apply_room_detail_immediate(self, oda, kat_planina_don=True, from_floor_plan=False):
        """Animasyonsuz olarak seçilen odanın iç görünümüne geçer."""
        self._transition = None
        self.detail_room = oda
        self.selected_room = oda
        self.can_return_floor_plan = kat_planina_don
        self.mode = "room_detail"
        self.hovered_room_no = None
        self.canvas.config(cursor="")
        self.canvas.itemconfigure(self.tip_bg, state="hidden")
        self.canvas.itemconfigure(self.tip_text, state="hidden")

        self._build_room_detail_scene(oda)
        if from_floor_plan:
            self.zoom = 10.8
            self.pitch = math.radians(38)
        # Balkonlu odalarda kamera merkezini balkona doğru biraz kaydır ki ikisi de kadraja sığsın
        self.goal_tx = -self.rm_balcony_w * 0.18
        self.goal_ty = 1.05
        self.goal_tz = 0.0
        self.goal_pitch = math.radians(28)
        self.goal_zoom = 17.2 if oda.tip in ("Suit", "Aile Odası") else (16.0 if self.rm_balcony_w else 15.2)
        self.auto_rotate = True
        self.camera_lerp_yaw = False
        self._sync_mode_ui()
        self._render()

    def show_exterior(self, animate=False):
        """Otelin dış görünümüne (istenirse yakınlaşma animasyonuyla) geçer."""
        if not self.allow_exterior:
            return
        if animate and self.mode == "floor_plan":
            self.auto_rotate = False
            self.goal_tx = 0.0
            self.goal_ty = 0.45
            self.goal_tz = 0.0
            self.goal_zoom = 28.0
            self.goal_pitch = math.radians(34)
            self._transition = {
                "stage": "zoom_out",
                "to_mode": "exterior",
                "frames": 0,
                "max_frames": 10,
                "payload": {"from_kat": self.active_floor},
            }
            return
        self._apply_exterior_Immediate()

    def show_floor_plan(self, giris, cikis, kisi, kat=None, animate=True):
        """Arama tarihleri ve kişi sayısına göre kat planını gösterir.

        Odalar müsait/dolu/kapasite yetersiz durumlarına göre renklendirilir.
        """
        katlar = self._mevcut_katlar()
        hedef_kat = kat if (kat is not None and kat in katlar) else (
            self.active_floor if self.active_floor in katlar else katlar[0]
        )

        if animate and self.mode == "exterior":
            self.auto_rotate = False
            self.camera_lerp_yaw = False
            self.goal_tx = 0.0
            self.goal_ty = (hedef_kat - 0.5) * self.ext_kat_h
            self.goal_tz = 0.0
            self.goal_zoom = 8.8
            self.goal_pitch = math.radians(26)
            self._transition = {
                "stage": "zoom_in",
                "to_mode": "floor_plan",
                "frames": 0,
                "max_frames": 11,
                "payload": {"giris": giris, "cikis": cikis, "kisi": kisi, "kat": hedef_kat, "from_exterior": True},
            }
            return

        if animate and self.mode == "room_detail":
            self.auto_rotate = False
            self.camera_lerp_yaw = False
            self.goal_zoom = 25.5
            self.goal_pitch = math.radians(52)
            self._transition = {
                "stage": "zoom_out",
                "to_mode": "floor_plan",
                "frames": 0,
                "max_frames": 10,
                "payload": {"giris": giris, "cikis": cikis, "kisi": kisi, "kat": hedef_kat, "from_room": True},
            }
            return

        self._apply_floor_plan_immediate(giris, cikis, kisi, kat=hedef_kat)

    def show_room_detail(self, oda, kat_planina_don=True, animate=True):
        """Kat planında seçilen odaya yakınlaşarak odanın iç görünümünü açar."""
        oda_pos = (0.0, 0.0)
        for r in self.fp_rooms:
            if r["oda"].no == oda.no:
                oda_pos = (r["cx"], r["cz"])
                break
        self._last_room_coords = oda_pos

        if animate and self.mode == "floor_plan":
            self.auto_rotate = False
            self.camera_lerp_yaw = False
            self.goal_tx = oda_pos[0]
            self.goal_ty = 0.25
            self.goal_tz = oda_pos[1]
            self.goal_zoom = 6.2
            self.goal_pitch = math.radians(46)
            self._transition = {
                "stage": "zoom_in",
                "to_mode": "room_detail",
                "frames": 0,
                "max_frames": 10,
                "payload": {"oda": oda, "kat_planina_don": kat_planina_don, "from_floor_plan": True},
            }
            return

        self._apply_room_detail_immediate(oda, kat_planina_don=kat_planina_don)

    def finish_transition(self):
        """Aktif bir zoom geçişi varsa beklemeden hedef görünüme tamamlar."""
        if not self._transition:
            return
        tr = self._transition
        self._transition = None
        p = tr["payload"]
        if tr["to_mode"] == "floor_plan":
            self._apply_floor_plan_immediate(
                p["giris"],
                p["cikis"],
                p["kisi"],
                kat=p["kat"],
                from_exterior=p.get("from_exterior", False),
                from_room=p.get("from_room", False),
            )
        elif tr["to_mode"] == "room_detail":
            self._apply_room_detail_immediate(
                p["oda"],
                kat_planina_don=p["kat_planina_don"],
                from_floor_plan=p.get("from_floor_plan", False),
            )
        else:
            self._apply_exterior_Immediate(from_kat=p.get("from_kat"))

    def refresh_current_view(self):
        """Rezervasyon oluşturma/iptal veya oda değişikliği sonrası aktif 3D sahneyi tazeler."""
        if self.mode == "floor_plan":
            self._build_floor_plan_scene()
            self._rebuild_floor_controls()
        elif self.mode == "room_detail" and self.detail_room is not None:
            try:
                guncel_oda = self.otel.oda_bul(self.detail_room.no)
                self.detail_room = guncel_oda
                self._build_room_detail_scene(guncel_oda)
            except Exception:
                self._apply_exterior_Immediate()
        else:
            self._build_exterior_scene()
        self._render()

    # ------------------------------------------------------------------
    # 3D Geometri Primitifleri
    # ------------------------------------------------------------------
    @staticmethod
    def _shade_hex(hex_color, rf, gf=None, bf=None):
        """Rengi verilen oranlarla koyulaştırır ya da açar (0-255 aralığında tutar)."""
        if gf is None:
            gf = rf
        if bf is None:
            bf = rf
        h = hex_color.lstrip("#")
        r = max(0, min(255, int(int(h[0:2], 16) * rf)))
        g = max(0, min(255, int(int(h[2:4], 16) * gf)))
        b = max(0, min(255, int(int(h[4:6], 16) * bf)))
        return f"#{r:02x}{g:02x}{b:02x}"

    def _make_face(self, pts, day_color, outline=""):
        """Yüzeyin güneş ışığına göre açısını hesaplar ve gölgelendirilmiş rengiyle döndürür."""
        p0, p1, p2 = pts[0], pts[1], pts[2]
        ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
        nx = vy * uz - vz * uy
        ny = vz * ux - vx * uz
        nz = vx * uy - vy * ux
        nlen = math.sqrt(nx * nx + ny * ny + nz * nz)
        if nlen > 1e-9:
            lx, ly, lz = self.light_dir
            dot = (nx * lx + ny * ly + nz * lz) / nlen
            bright = 0.68 + 0.32 * ((dot + 1.0) * 0.5)
        else:
            bright = 0.88
        day_fill = self._shade_hex(day_color, bright)
        return (pts, day_fill, outline)

    def _make_floor_poly(self, pts, day_color, outline=""):
        return (pts, day_color, outline)

    def _make_box_faces(
        self,
        x0,
        y0,
        z0,
        dx,
        dy,
        dz,
        color,
        outline="",
        skip=(),
        face_colors=None,
    ):
        """Kutu biçimli bir cismin (duvar, yatak, bina) altı yüzeyini oluşturur."""
        x1, y1, z1 = x0 + dx, y0 + dy, z0 + dz
        face_colors = face_colors or {}
        specs = [
            ("-Z", [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]),
            ("+Z", [(x1, y0, z1), (x0, y0, z1), (x0, y1, z1), (x1, y1, z1)]),
            ("-X", [(x0, y0, z1), (x0, y0, z0), (x0, y1, z0), (x0, y1, z1)]),
            ("+X", [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)]),
            ("+Y", [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]),
            ("-Y", [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)]),
        ]
        faces = []
        for tag, pts in specs:
            if tag in skip:
                continue
            f_col = face_colors.get(tag, color)
            faces.append(self._make_face(pts, f_col, outline))
        return faces

    def _make_cylinder(
        self,
        cx,
        cz,
        y0,
        y1,
        r0,
        r1,
        color,
        outline="",
        sides=8,
        top_cap=True,
        top_color=None,
    ):
        """Silindir biçimli bir cismin (ağaç gövdesi, şemsiye direği) yüzeylerini oluşturur."""
        faces = []
        ring0, ring1 = [], []
        for k in range(sides):
            ang = (2.0 * math.pi * k) / sides
            ca, sa = math.cos(ang), math.sin(ang)
            ring0.append((cx + r0 * ca, y0, cz + r0 * sa))
            ring1.append((cx + r1 * ca, y1, cz + r1 * sa))

        for k in range(sides):
            kn = (k + 1) % sides
            faces.append(
                self._make_face([ring0[k], ring0[kn], ring1[kn], ring1[k]], color, outline)
            )
        if top_cap:
            faces.append(
                self._make_face(ring1, top_color if top_color else color, outline)
            )
        return faces

    def _make_tree(self, ax, az, scale=1.0):
        """Gövde ve yapraklardan oluşan bir ağaç modeli oluşturur."""
        agac = []
        agac.extend(
            self._make_cylinder(
                ax, az, 0.0, 1.0 * scale, 0.14 * scale, 0.10 * scale, PALET["wood"], PALET["wood_dark"], sides=6
            )
        )
        w1 = 0.96 * scale
        agac.extend(
            self._make_box_faces(
                ax - w1 * 0.5, 0.95 * scale, az - w1 * 0.5, w1, 0.95 * scale, w1, "#2D6A4F", "#1B4332", skip={"-Y"}
            )
        )
        w2 = 0.64 * scale
        agac.extend(
            self._make_box_faces(
                ax - w2 * 0.5, 1.85 * scale, az - w2 * 0.5, w2, 0.65 * scale, w2, "#40916C", "#1B4332", skip={"-Y"}
            )
        )
        return agac

    # ------------------------------------------------------------------
    # Sahne 1: Geniş Sahil / Resort Manzaralı Dış Otel Kompleksi
    # ------------------------------------------------------------------
    def _build_exterior_scene(self):
        """Otelin dış sahnesini kurar.

        Çimen alan, sahil ve deniz, giriş yolu, havuz terası, ana bina katları, yan binalar,
        şezlong, şemsiye ve ağaçlar bu sahnede yer alır.
        """
        self.ext_ground_polys.clear()
        self.ext_floors.clear()
        self.ext_roof_faces.clear()
        self.ext_canopy_faces.clear()
        self.ext_side_buildings.clear()
        self.ext_props.clear()

        # 1. Geniş çimen arazi (havada uçma hissini bitiren ızgara karolar)
        xs = [-46.0, -16.0, 16.0, 46.0]
        zs = [-34.0, -10.0, 6.0, 20.5]
        for ix in range(len(xs) - 1):
            for iz in range(len(zs) - 1):
                renk = "#7FA87C" if (ix + iz) % 2 == 0 else "#749D71"
                self.ext_ground_polys.append(
                    self._make_floor_poly(
                        [(xs[ix], 0.0, zs[iz]), (xs[ix + 1], 0.0, zs[iz]),
                         (xs[ix + 1], 0.0, zs[iz + 1]), (xs[ix], 0.0, zs[iz + 1])],
                        renk,
                        "",
                    )
                )

        # 2. Uzak kenarda Altın Kum Sahil ve Kıyı / Deniz Katmanları (+Z yönü)
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-46.0, 0.01, 20.0), (46.0, 0.01, 20.0), (46.0, 0.01, 27.5), (-46.0, 0.01, 27.5)],
                "#ECD39F",
                "#D6B97D",
            )
        )
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-46.0, 0.015, 27.3), (46.0, 0.015, 27.3), (46.0, 0.015, 28.8), (-46.0, 0.015, 28.8)],
                "#BAE6FD",
                "",
            )
        )
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-46.0, 0.015, 28.8), (46.0, 0.015, 28.8), (46.0, 0.015, 36.5), (-46.0, 0.015, 36.5)],
                "#0EA5E9",
                "",
            )
        )
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-46.0, 0.015, 36.5), (46.0, 0.015, 36.5), (46.0, 0.015, 58.0), (-46.0, 0.015, 58.0)],
                "#0369A1",
                "",
            )
        )

        # 3. Taş Avlu, Giriş Bulvarı, Yan Yürüyüş Yolları ve Kırmızı Halı
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-15.5, 0.02, -6.2), (15.5, 0.02, -6.2), (15.5, 0.02, 5.2), (-15.5, 0.02, 5.2)],
                "#DBD4CA",
                "#A8A095",
            )
        )
        # Ön giriş yolu
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-2.4, 0.02, -34.0), (2.4, 0.02, -34.0), (2.4, 0.02, -6.2), (-2.4, 0.02, -6.2)],
                "#94A3B8",
                "#64748B",
            )
        )
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-0.15, 0.025, -33.0), (0.15, 0.025, -33.0), (0.15, 0.025, -7.2), (-0.15, 0.025, -7.2)],
                "#E2E8F0",
                "",
            )
        )
        # Kırmızı giriş halısı
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-1.1, 0.03, -6.2), (1.1, 0.03, -6.2), (1.1, 0.03, -3.0), (-1.1, 0.03, -3.0)],
                "#8C3B4A",
                "#5B2330",
            )
        )

        # 4. Arka Havuz Terası, 3D Havuz, Sahil Yolu ve Ahşap İskele
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-11.5, 0.02, 5.2), (11.5, 0.02, 5.2), (11.5, 0.02, 16.4), (-11.5, 0.02, 16.4)],
                "#EAE3D7",
                "#B8B0A4",
            )
        )
        # Havuz bordürü + Turkuaz havuz suyu
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-7.2, 0.03, 5.8), (7.2, 0.03, 5.8), (7.2, 0.03, 14.0), (-7.2, 0.03, 14.0)],
                "#F8FAFC",
                "#94A3B8",
            )
        )
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-6.6, 0.04, 6.4), (6.6, 0.04, 6.4), (6.6, 0.04, 13.4), (-6.6, 0.04, 13.4)],
                "#22B8CF",
                "#0891B2",
            )
        )
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-5.6, 0.045, 7.4), (5.6, 0.045, 7.4), (5.6, 0.045, 8.6), (-5.6, 0.045, 8.6)],
                "#67E8F9",
                "",
            )
        )
        # Sahile inen yol + ahşap iskele
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-1.4, 0.025, 16.4), (1.4, 0.025, 16.4), (1.4, 0.025, 25.0), (-1.4, 0.025, 25.0)],
                "#B08968",
                "#7F5539",
            )
        )
        self.ext_ground_polys.append(
            self._make_floor_poly(
                [(-1.1, 0.05, 25.0), (1.1, 0.05, 25.0), (1.1, 0.05, 33.2), (-1.1, 0.05, 33.2)],
                "#8D6E63",
                "#4E342E",
            )
        )

        # 5. Büyütülmüş Ana Otel Binası (w=10.6, d=6.0, kat_h=1.45, kat kat opak)
        kat_sayisi = max(4, len(self._mevcut_katlar()))
        w, d = 10.6, 6.0
        hw, hd = w * 0.5, d * 0.5
        self.ext_hw, self.ext_hd = hw, hd
        kat_h = self.ext_kat_h
        bina_h = kat_sayisi * kat_h

        for k in range(kat_sayisi):
            y0 = k * kat_h
            govde_h = kat_h - 0.12
            body = self._make_box_faces(
                -hw, y0, -hd, w, govde_h, d, PALET["wall"], "#64748B", skip={"-Y", "+Y"}
            )
            silme_renk = PALET["metal"] if k >= kat_sayisi - 2 else "#94A3B8"
            cornice = self._make_box_faces(
                -hw - 0.10, y0 + govde_h, -hd - 0.10, w + 0.20, 0.12, d + 0.20, silme_renk, "#475569", skip={"-Y"}
            )

            py0 = y0 + 0.30
            pencere_h = 0.78 if k == kat_sayisi - 1 else 0.64
            py1 = py0 + pencere_h
            cam_renk = "#CFE8F7" if k < kat_sayisi - 1 else "#FDE68A"

            front_quads, back_quads = [], []
            z_f, z_b = -hd - 0.03, hd + 0.03
            for px in (-4.2, -2.8, -1.4, 0.0, 1.4, 2.8, 4.2):
                x0, x1 = px - 0.46, px + 0.46
                if not (k == 0 and abs(px) < 1.5):
                    front_quads.append(
                        self._make_face([(x0, py0, z_f), (x1, py0, z_f), (x1, py1, z_f), (x0, py1, z_f)], cam_renk, "#334155")
                    )
                back_quads.append(
                    self._make_face([(x1, py0, z_b), (x0, py0, z_b), (x0, py1, z_b), (x1, py1, z_b)], cam_renk, "#334155")
                )

            if k == 0:
                front_quads.append(
                    self._make_face([(-1.25, 0.0, z_f), (1.25, 0.0, z_f), (1.25, 1.22, z_f), (-1.25, 1.22, z_f)], "#93C5FD", "#1E293B")
                )

            left_quads, right_quads = [], []
            x_l, x_r = -hw - 0.03, hw + 0.03
            for pz in (-1.9, -0.65, 0.65, 1.9):
                z0, z1 = pz - 0.42, pz + 0.42
                left_quads.append(
                    self._make_face([(x_l, py0, z1), (x_l, py0, z0), (x_l, py1, z0), (x_l, py1, z1)], cam_renk, "#334155")
                )
                right_quads.append(
                    self._make_face([(x_r, py0, z0), (x_r, py0, z1), (x_r, py1, z1), (x_r, py1, z0)], cam_renk, "#334155")
                )

            self.ext_floors.append(
                {
                    "body": body,
                    "cornice": cornice,
                    "front": front_quads,
                    "back": back_quads,
                    "left": left_quads,
                    "right": right_quads,
                }
            )

        # Çatı parapet + altın penthouse tacı
        self.ext_roof_faces.extend(
            self._make_box_faces(-hw + 0.35, bina_h, -hd + 0.35, w - 0.70, 0.34, d - 0.70, PALET["headboard"], "#1E293B", skip={"-Y"})
        )
        self.ext_roof_faces.extend(
            self._make_box_faces(-2.4, bina_h + 0.34, -1.4, 4.8, 0.42, 2.8, PALET["metal"], "#92400E", skip={"-Y"})
        )

        # Ön giriş sundurması (-Z cephesi)
        self.ext_canopy_faces.extend(
            self._make_box_faces(-1.7, 1.25, -hd - 1.15, 3.4, 0.16, 1.20, PALET["headboard"], PALET["metal"], skip={"-Y"})
        )
        for sx in (-1.50, 1.40):
            self.ext_canopy_faces.extend(
                self._make_box_faces(sx, 0.0, -hd - 1.05, 0.10, 1.25, 0.10, PALET["metal"], "#78350F", skip={"-Y"})
            )

        # 6. Yan Geniş Binalar (Sol: Açık Büfe & Restoran, Sağ: Spa & Kafe Pavilyonu)
        self.ext_side_buildings.append(
            self._make_side_pavilion(-14.2, -7.6, -2.8, 2.8, 2.35, "#EFE7DA", "#6E4B32", "#BAE6FD")
        )
        self.ext_side_buildings.append(
            self._make_side_pavilion(7.6, 13.8, -2.5, 2.5, 2.15, "#EBE4D8", PALET["headboard"], "#CFE8F7")
        )

        # 7. Havuz barı / çardak, şezlonglar, şemsiyeler ve ağaçlar
        bar = []
        for bx in (8.2, 10.6):
            for bz in (9.0, 11.4):
                bar.extend(self._make_box_faces(bx, 0.0, bz, 0.12, 1.55, 0.12, PALET["wood"], PALET["wood_dark"], skip={"-Y"}))
        bar.extend(self._make_box_faces(8.4, 0.0, 9.2, 2.1, 0.75, 0.70, "#8C623E", PALET["wood_dark"], skip={"-Y"}))
        bar.extend(self._make_box_faces(8.0, 1.55, 8.8, 2.9, 0.22, 2.9, PALET["metal"], "#78350F", skip={"-Y"}))
        self.ext_props.append((9.45, 10.25, bar))

        # Havuz kenarı şezlonglar
        for sx in (-5.2, -2.6, 0.0, 2.6, 5.2):
            sez = []
            sez.extend(self._make_box_faces(sx - 0.35, 0.05, 14.4, 0.70, 0.16, 1.35, "#F8FAFC", "#94A3B8", skip={"-Y"}))
            sez.extend(self._make_box_faces(sx - 0.32, 0.21, 14.5, 0.64, 0.08, 1.15, "#0284C7", "#0369A1", skip={"-Y"}))
            self.ext_props.append((sx, 15.05, sez))

        # Havuz & Plaj Şemsiyeleri
        for ux, uz, col in (
            (-3.9, 15.0, "#E07A5F"),
            (3.9, 15.0, "#2A9D8F"),
            (-7.5, 22.8, "#E07A5F"),
            (0.0, 22.5, "#F2CC8F"),
            (7.5, 22.8, "#2A9D8F"),
        ):
            sem = []
            sem.extend(self._make_cylinder(ux, uz, 0.0, 1.45, 0.06, 0.05, PALET["wood"], PALET["wood_dark"], sides=6))
            sem.extend(self._make_box_faces(ux - 0.80, 1.42, uz - 0.80, 1.60, 0.20, 1.60, col, "#475569", skip={"-Y"}))
            self.ext_props.append((ux, uz, sem))

        # Çevre ağaçları (giriş yolu, yan binalar, havuz çevresi, sahil hattı)
        agac_konumlari = (
            (-4.2, -18.0, 1.0), (4.2, -18.0, 1.0),
            (-4.2, -10.5, 1.05), (4.2, -10.5, 1.05),
            (-16.2, -4.5, 1.1), (-16.2, 4.0, 1.0),
            (15.8, -4.2, 1.1), (15.8, 3.8, 1.0),
            (-10.8, 8.2, 1.0), (-10.8, 15.0, 1.05),
            (10.8, 15.2, 1.0),
            (-16.5, 17.5, 1.05), (16.5, 17.5, 1.05),
        )
        for ax, az, sc in agac_konumlari:
            self.ext_props.append((ax, az, self._make_tree(ax, az, sc)))

    def _make_side_pavilion(self, x0, x1, z0, z1, h, duvar_renk, cati_renk, cam_renk):
        """Ana binanın yanındaki tek katlı bir yan binayı (restoran, spa) oluşturur."""
        w, d = x1 - x0, z1 - z0
        body = self._make_box_faces(x0, 0.0, z0, w, h, d, duvar_renk, "#64748B", skip={"-Y", "+Y"})
        roof = self._make_box_faces(
            x0 - 0.25, h, z0 - 0.25, w + 0.50, 0.24, d + 0.50, cati_renk, "#1E293B", skip={"-Y"}
        )
        roof.extend(
            self._make_box_faces(x0 + 0.35, h + 0.24, z0 + 0.35, w - 0.70, 0.26, d - 0.70, PALET["metal"], "#78350F", skip={"-Y"})
        )

        front_q, back_q, left_q, right_q = [], [], [], []
        py0, py1 = 0.35, h - 0.35
        zf, zb = z0 - 0.03, z1 + 0.03
        for frac in (0.28, 0.72):
            px = x0 + w * frac
            front_q.append(self._make_face([(px - 0.75, py0, zf), (px + 0.75, py0, zf), (px + 0.75, py1, zf), (px - 0.75, py1, zf)], cam_renk, "#334155"))
            back_q.append(self._make_face([(px + 0.75, py0, zb), (px - 0.75, py0, zb), (px - 0.75, py1, zb), (px + 0.75, py1, zb)], cam_renk, "#334155"))

        xl, xr = x0 - 0.03, x1 + 0.03
        pz = (z0 + z1) * 0.5
        left_q.append(self._make_face([(xl, py0, pz + 0.90), (xl, py0, pz - 0.90), (xl, py1, pz - 0.90), (xl, py1, pz + 0.90)], cam_renk, "#334155"))
        right_q.append(self._make_face([(xr, py0, pz - 0.90), (xr, py0, pz + 0.90), (xr, py1, pz + 0.90), (xr, py1, pz - 0.90)], cam_renk, "#334155"))

        return {
            "cx": (x0 + x1) * 0.5,
            "cz": (z0 + z1) * 0.5,
            "x0": x0,
            "x1": x1,
            "z0": z0,
            "z1": z1,
            "body": body,
            "roof": roof,
            "front": front_q,
            "back": back_q,
            "left": left_q,
            "right": right_q,
        }

    # ------------------------------------------------------------------
    # Sahne 2: Kuş Bakışı 3D Kat Planı (Kapılı Odalar + Asansör Holü)
    # ------------------------------------------------------------------
    def _build_floor_plan_scene(self):
        """Aktif katın kat planını kurar: odalar, kapılar, koridor ve asansör holü."""
        self.fp_base_faces.clear()
        self.fp_floor_polys.clear()
        self.fp_elevator_faces.clear()
        self.fp_rooms.clear()

        kat = self.active_floor
        kat_odalar = sorted(
            [o for o in self.otel.odalar if max(1, o.no // 100) == kat],
            key=lambda o: o.no,
        )

        n = len(kat_odalar)
        ust_say = max(1, (n + 1) // 2)
        alt_say = max(1, n - ust_say)
        sutun_say = max(ust_say, alt_say, 3)

        oda_w = min(2.45, 9.4 / sutun_say)
        toplam_w = sutun_say * oda_w
        x_bas = -toplam_w * 0.5 + 0.55
        oda_d = 2.25
        koridor_yarim = 0.80
        toplam_d = 2 * oda_d + 2 * koridor_yarim
        asansor_uz = 1.75

        # Genişletilmiş taban kaide + koridor & asansör holü zemini
        self.fp_base_faces.extend(
            self._make_box_faces(
                x_bas - asansor_uz - 0.25,
                -0.25,
                -toplam_d * 0.5 - 0.35,
                toplam_w + asansor_uz + 0.60,
                0.25,
                toplam_d + 0.70,
                "#475569",
                "#1E293B",
                skip={"+Y", "-Y"},
            )
        )
        self.fp_floor_polys.append(
            self._make_floor_poly(
                [
                    (x_bas - asansor_uz - 0.25, 0.0, -toplam_d * 0.5 - 0.35),
                    (x_bas + toplam_w + 0.35, 0.0, -toplam_d * 0.5 - 0.35),
                    (x_bas + toplam_w + 0.35, 0.0, toplam_d * 0.5 + 0.35),
                    (x_bas - asansor_uz - 0.25, 0.0, toplam_d * 0.5 + 0.35),
                ],
                PALET["corridor_a"],
                "#94A3B8",
            )
        )
        # Koridor halı şeridi
        self.fp_floor_polys.append(
            self._make_floor_poly(
                [
                    (x_bas - 0.15, 0.01, -0.45),
                    (x_bas + toplam_w - 0.15, 0.01, -0.45),
                    (x_bas + toplam_w - 0.15, 0.01, 0.45),
                    (x_bas - 0.15, 0.01, 0.45),
                ],
                PALET["metal"] if kat >= 4 else PALET["corridor_carpet"],
                "#475569",
            )
        )

        # Sağ koridor ucu duvarı
        self.fp_base_faces.extend(
            self._make_box_faces(x_bas + toplam_w, 0.0, -koridor_yarim, 0.14, 0.65, 2 * koridor_yarim, "#64748B", "#334155", skip={"-Y"})
        )

        # Sol koridor başında ASANSÖR şaftı, çift metal kapı ve kat göstergesi
        ax0 = x_bas - asansor_uz
        self.fp_elevator_faces.extend(
            self._make_box_faces(ax0, 0.0, -0.92, 1.32, 0.96, 1.84, "#334155", "#0F172A", skip={"-Y"})
        )
        # Çift sürgülü gümüş asansör kapısı (+X yüzü)
        self.fp_elevator_faces.extend(
            self._make_box_faces(ax0 + 1.32, 0.02, -0.52, 0.04, 0.78, 0.50, "#CBD5E1", "#475569", skip={"-Y"})
        )
        self.fp_elevator_faces.extend(
            self._make_box_faces(ax0 + 1.32, 0.02, 0.02, 0.04, 0.78, 0.50, "#94A3B8", "#475569", skip={"-Y"})
        )
        # Altın kat göstergesi bandı + çağrı paneli
        self.fp_elevator_faces.extend(
            self._make_box_faces(ax0 + 1.32, 0.82, -0.35, 0.05, 0.10, 0.70, PALET["metal"], "#78350F", skip={"-Y"})
        )
        self.fp_elevator_faces.extend(
            self._make_box_faces(ax0 + 1.32, 0.35, 0.62, 0.04, 0.22, 0.12, "#0F172A", PALET["metal"], skip={"-Y"})
        )
        self.fp_elevator_label_pos = (ax0 + 0.66, 1.02, 0.0)

        for idx, oda in enumerate(kat_odalar):
            if idx < ust_say:
                sira_idx = idx
                z0 = koridor_yarim
                ust_sira = True
            else:
                sira_idx = idx - ust_say
                z0 = -koridor_yarim - oda_d
                ust_sira = False

            x0 = x_bas + sira_idx * oda_w
            cx = x0 + oda_w * 0.5
            cz = z0 + oda_d * 0.5

            musait_tarih = self.otel.oda_musait_mi(oda.no, self.search_giris, self.search_cikis)
            if not musait_tarih:
                status = "dolu"
                zemin_renk = "#FECACA"
                kenar_renk = "#DC2626"
                duvar_renk = "#FCA5A5"
                yatak_renk = "#EF4444"
            elif oda.kapasite < self.search_kisi:
                status = "kapasite"
                zemin_renk = "#E2E8F0"
                kenar_renk = "#64748B"
                duvar_renk = "#CBD5E1"
                yatak_renk = "#94A3B8"
            else:
                status = "musait"
                zemin_renk = "#FEF3C7" if oda.tip == "Suit" else "#D1FAE5"
                kenar_renk = "#B45309" if oda.tip == "Suit" else "#059669"
                duvar_renk = "#E7E2DA"
                yatak_renk = "#C9A25B" if oda.tip == "Suit" else "#10B981"

            zemin_pts = [
                (x0 + 0.06, 0.03, z0 + 0.06),
                (x0 + oda_w - 0.06, 0.03, z0 + 0.06),
                (x0 + oda_w - 0.06, 0.03, z0 + oda_d - 0.06),
                (x0 + 0.06, 0.03, z0 + oda_d - 0.06),
            ]
            hover_renk = "#FDE68A" if status == "musait" else zemin_renk

            duvar_h = 0.72
            dw = 0.09
            blok = []
            # Sol ve sağ yan duvarlar
            blok.extend(self._make_box_faces(x0, 0.0, z0, dw, duvar_h, oda_d, duvar_renk, "#475569", skip={"-Y"}))
            blok.extend(self._make_box_faces(x0 + oda_w - dw, 0.0, z0, dw, duvar_h, oda_d, duvar_renk, "#475569", skip={"-Y"}))
            # Dış duvar
            dis_z = (z0 + oda_d - dw) if ust_sira else z0
            blok.extend(self._make_box_faces(x0 + dw, 0.0, dis_z, oda_w - 2 * dw, duvar_h, dw, duvar_renk, "#475569", skip={"-Y"}))

            # Koridora bakan iç duvar + kapı boşluğu + ahşap oda kapısı + altın kol
            ic_z = z0 if ust_sira else (z0 + oda_d - dw)
            kapi_w = 0.68
            ic_w = oda_w - 2 * dw
            yan_w = max(0.18, (ic_w - kapi_w) * 0.5)
            blok.extend(self._make_box_faces(x0 + dw, 0.0, ic_z, yan_w, duvar_h, dw, duvar_renk, "#475569", skip={"-Y"}))
            blok.extend(self._make_box_faces(x0 + oda_w - dw - yan_w, 0.0, ic_z, yan_w, duvar_h, dw, duvar_renk, "#475569", skip={"-Y"}))

            kapi_x0 = x0 + dw + yan_w
            kapi_renk = "#6E4B32"
            # Ahşap kapı kanadı + altın kapı kolu
            blok.extend(self._make_box_faces(kapi_x0 + 0.02, 0.02, ic_z + 0.01, kapi_w - 0.04, 0.68, 0.07, kapi_renk, "#362418", skip={"-Y"}))
            blok.extend(self._make_box_faces(kapi_x0 + kapi_w - 0.16, 0.34, ic_z - 0.02, 0.08, 0.06, 0.13, PALET["metal"], "#78350F", skip={"-Y"}))

            # Yatak + yastık
            yw = min(1.05, oda_w * 0.52)
            yd = 1.15
            yx0 = cx - yw * 0.5
            yz0 = (z0 + oda_d - yd - 0.25) if ust_sira else (z0 + 0.25)
            blok.extend(self._make_box_faces(yx0, 0.04, yz0, yw, 0.28, yd, yatak_renk, "#1E293B", skip={"-Y"}))
            yastik_z = (yz0 + yd - 0.28) if ust_sira else (yz0 + 0.06)
            blok.extend(self._make_box_faces(yx0 + 0.10, 0.32, yastik_z, yw - 0.20, 0.10, 0.22, "#FFFFFF", "#CBD5E1", skip={"-Y"}))

            self.fp_rooms.append(
                {
                    "oda": oda,
                    "status": status,
                    "cx": cx,
                    "cz": cz,
                    "floor_pts": zemin_pts,
                    "day_fill": zemin_renk,
                    "hover_fill": hover_renk,
                    "outline": kenar_renk,
                    "faces": blok,
                }
            )

    # ------------------------------------------------------------------
    # Sahne 3: Tek odanın 3D iç mekân modeli (kameraya bakan duvarlar kesik çizilir)
    # ------------------------------------------------------------------
    def _build_room_detail_scene(self, oda):
        """Seçilen odanın iç mekân modelini kurar.

        Oda tipine göre ölçüler değişir; yatak, masa, banyo ve (varsa) balkon eklenir.
        """
        self.rm_slab_faces.clear()
        self.rm_floor_polys.clear()
        self.rm_wall_groups.clear()
        self.rm_corner_pillars.clear()
        self.rm_furniture.clear()
        self.rm_balcony_slab.clear()
        self.rm_balcony_floor.clear()
        self.rm_balcony_blocks.clear()
        self.rm_partitions.clear()
        self.rm_labels.clear()

        # Oda boyutları (genişlik, derinlik, yükseklik), banyo boyutu (x, z) ve balkon genişliği.
        # Tek kişilik odalarda balkon yok, pencere var (oda görsellerindeki gibi).
        if oda.tip == "Suit":
            self.rm_rw, self.rm_rd, self.rm_rh = 7.0, 5.6, 3.0
            banyo_w, banyo_d, self.rm_balcony_w = 1.6, 1.9, 1.95
        elif oda.tip == "Aile Odası":
            self.rm_rw, self.rm_rd, self.rm_rh = 6.8, 5.4, 2.9
            banyo_w, banyo_d, self.rm_balcony_w = 1.5, 1.7, 1.4
        elif oda.tip == "Çift Kişilik":
            self.rm_rw, self.rm_rd, self.rm_rh = 6.0, 5.0, 2.8
            banyo_w, banyo_d, self.rm_balcony_w = 1.5, 1.7, 1.4
        else:
            self.rm_rw, self.rm_rd, self.rm_rh = 5.2, 4.6, 2.8
            banyo_w, banyo_d, self.rm_balcony_w = 1.3, 1.6, 0.0

        hw, hd, rh, wt = self.rm_rw * 0.5, self.rm_rd * 0.5, self.rm_rh, self.rm_wt
        p = PALET

        # Banyo odanın ön-sağ köşesinde: x ∈ [banyo_x0, hw], z ∈ [-hd, banyo_z1]
        banyo_x0 = hw - banyo_w
        banyo_z1 = -hd + banyo_d
        # Oda giriş kapısı sağ duvarda, banyonun hemen arkasında
        kapi_z0 = banyo_z1 + 0.15

        self.rm_slab_faces = self._make_box_faces(
            -hw - wt, -0.22, -hd - wt, self.rm_rw + 2 * wt, 0.22, self.rm_rd + 2 * wt, p["wall_cut"], "#334155", skip={"+Y", "-Y"}
        )

        cols, rows = 4, 4
        tw, td = self.rm_rw / cols, self.rm_rd / rows
        for r in range(rows):
            for c in range(cols):
                x0 = -hw + c * tw
                z0 = -hd + r * td
                if oda.tip == "Suit":
                    col = p["marble_a"] if (r + c) % 2 == 0 else p["marble_b"]
                else:
                    col = p["floor_a"] if (r + c) % 2 == 0 else p["floor_b"]
                self.rm_floor_polys.append(
                    self._make_floor_poly(
                        [(x0, 0.0, z0), (x0 + tw, 0.0, z0), (x0 + tw, 0.0, z0 + td), (x0, 0.0, z0 + td)],
                        col,
                        self._shade_hex(col, 0.90),
                    )
                )

        # Halı banyonun zeminine taşmasın diye oda genişliğinin %46'sı kadar
        rw_rug = self.rm_rw * 0.46
        rd_rug = self.rm_rd * 0.50
        self.rm_floor_polys.append(
            self._make_floor_poly(
                [(-rw_rug * 0.5, 0.012, -rd_rug * 0.5), (rw_rug * 0.5, 0.012, -rd_rug * 0.5),
                 (rw_rug * 0.5, 0.012, rd_rug * 0.5), (-rw_rug * 0.5, 0.012, rd_rug * 0.5)],
                p["rug_outer"],
                "#94A3B8",
            )
        )
        self.rm_floor_polys.append(
            self._make_floor_poly(
                [(-rw_rug * 0.42, 0.016, -rd_rug * 0.40), (rw_rug * 0.42, 0.016, -rd_rug * 0.40),
                 (rw_rug * 0.42, 0.016, rd_rug * 0.40), (-rw_rug * 0.42, 0.016, rd_rug * 0.40)],
                p["metal"] if oda.tip == "Suit" else p["rug_inner"],
                "",
            )
        )

        cut_col = p["wall_cut"]
        back_faces = self._make_box_faces(
            -hw, 0.0, hd, self.rm_rw, rh, wt, p["headboard"] if oda.tip == "Suit" else p["wall"], "#64748B",
            skip={"-Y"}, face_colors={"+Y": cut_col, "+Z": p["exterior_wall"]}
        )
        self.rm_wall_groups["back"] = (0.0, hd + wt * 0.5, back_faces)

        front_faces = self._make_box_faces(
            -hw, 0.0, -hd - wt, self.rm_rw, rh, wt, p["wall"], "#64748B",
            skip={"-Y"}, face_colors={"+Y": cut_col, "-Z": p["exterior_wall"]}
        )
        self.rm_wall_groups["front"] = (0.0, -hd - wt * 0.5, front_faces)

        right_faces = self._make_box_faces(
            hw, 0.0, -hd, wt, rh, self.rm_rd, p["wall"], "#64748B",
            skip={"-Y"}, face_colors={"+Y": cut_col, "+X": p["exterior_wall"]}
        )
        right_faces.extend(
            self._make_box_faces(hw - 0.04, 0.0, kapi_z0, 0.05, 2.05, 0.95, p["wood"], p["wood_dark"], skip={"-Y"})
        )
        self.rm_wall_groups["right"] = (hw + wt * 0.5, 0.0, right_faces)

        left_faces = self._make_box_faces(
            -hw - wt, 0.0, -hd, wt, rh, self.rm_rd, p["wall"], "#64748B",
            skip={"-Y"}, face_colors={"+Y": cut_col, "-X": p["exterior_wall"]}
        )
        if self.rm_balcony_w > 0:
            # Balkonlu odalarda pencere yerine yerden tavana cam balkon kapısı
            left_faces.extend(
                self._make_box_faces(-hw - 0.02, 0.0, -0.85, 0.06, 2.25, 1.70, "#CFE8F7", "#334155")
            )
            left_faces.extend(
                self._make_box_faces(-hw - 0.03, 0.0, -0.03, 0.08, 2.25, 0.06, p["railing"], "#0F172A")
            )
        else:
            left_faces.extend(
                self._make_box_faces(-hw - 0.02, 0.88, -0.85, 0.06, 1.35, 1.70, "#CFE8F7", "#334155")
            )
        for cz in (-1.05, 1.05):
            left_faces.extend(
                self._make_cylinder(-hw + 0.12, cz, 0.10, 2.35, 0.09, 0.09, p["curtain"], "#94A3B8", sides=8)
            )
        self.rm_wall_groups["left"] = (-hw - wt * 0.5, 0.0, left_faces)

        for key, x0, z0, adj in (
            ("bl", -hw - wt, hd, ("back", "left")),
            ("br", hw, hd, ("back", "right")),
            ("fl", -hw - wt, -hd - wt, ("front", "left")),
            ("fr", hw, -hd - wt, ("front", "right")),
        ):
            self.rm_corner_pillars[key] = (
                x0 + wt * 0.5,
                z0 + wt * 0.5,
                adj,
                self._make_box_faces(x0, 0.0, z0, wt, rh, wt, cut_col, "#475569", skip={"-Y"}),
            )

        if oda.tip == "Tek Kişilik":
            self._add_bed(-0.60, 0.60, hd - 0.15, 2.05, 1, p)
            self._add_nightstand(1.05, hd - 0.45, p)
        elif oda.tip == "Çift Kişilik":
            self._add_bed(-1.05, 0.95, hd - 0.15, 2.15, 2, p)
            self._add_nightstand(-1.45, hd - 0.45, p)
            self._add_nightstand(1.35, hd - 0.45, p)
        elif oda.tip == "Aile Odası":
            self._add_bed(-1.85, -0.05, hd - 0.15, 2.10, 2, p)
            self._add_bed(0.45, 1.45, hd - 0.15, 1.95, 1, p)
            self._add_bed(1.75, 2.75, hd - 0.15, 1.95, 1, p)
        else:
            self._add_bed(-1.15, 1.05, hd - 0.15, 2.25, 2, p, gold=True)
            self._add_nightstand(-1.60, hd - 0.45, p)
            self._add_nightstand(1.50, hd - 0.45, p)
            kanepe = []
            kanepe.extend(self._make_box_faces(-2.85, 0.0, -0.60, 0.85, 0.42, 1.80, p["chair"], "#1E293B", skip={"-Y"}))
            kanepe.extend(self._make_box_faces(-2.85, 0.42, -0.60, 0.24, 0.46, 1.80, p["chair"], "#1E293B", skip={"-Y"}))
            self.rm_furniture.append((-2.42, 0.30, kanepe))
            sehpa = self._make_box_faces(-1.65, 0.0, -0.25, 0.72, 0.36, 1.05, p["wood"], p["wood_dark"], skip={"-Y"})
            self.rm_furniture.append((-1.29, 0.27, sehpa))

        self._build_bathroom(oda, banyo_x0, banyo_z1, hw, hd, rh, p)
        if self.rm_balcony_w > 0:
            self._build_balcony(-hw - wt - self.rm_balcony_w, -hw - wt, hd, wt, p, lux=(oda.tip == "Suit"))

        masa_x = -0.95
        masa_z = -hd + 0.16
        masa = []
        masa.extend(self._make_box_faces(masa_x, 0.0, masa_z, 1.85, 0.70, 0.62, p["wood"], p["wood_dark"], skip={"-Y"}))
        masa.extend(self._make_box_faces(masa_x + 0.65, 0.70, masa_z + 0.18, 0.46, 0.26, 0.05, "#334155", "#0F172A", skip={"-Y"}))
        self.rm_furniture.append((masa_x + 0.92, masa_z + 0.31, masa))

        sandalye = []
        sandalye.extend(self._make_box_faces(-0.26, 0.0, masa_z + 0.78, 0.52, 0.44, 0.46, p["chair"], "#1E293B", skip={"-Y"}))
        sandalye.extend(self._make_box_faces(-0.26, 0.44, masa_z + 1.14, 0.52, 0.38, 0.10, p["chair"], "#1E293B", skip={"-Y"}))
        self.rm_furniture.append((0.0, masa_z + 1.01, sandalye))

    def _add_bed(self, x0, x1, z_bas, uzunluk, yastik_say, p, gold=False):
        """Odaya başlık, şilte ve yastıklardan oluşan bir yatak ekler."""
        bw = x1 - x0
        z_ayak = z_bas - uzunluk
        yatak = []
        yatak.extend(self._make_box_faces(x0 - 0.05, 0.0, z_bas - 0.14, bw + 0.10, 1.25, 0.14, p["headboard"], "#1E293B", skip={"-Y"}))
        yatak.extend(self._make_box_faces(x0, 0.12, z_ayak, bw, 0.22, uzunluk - 0.14, p["wood"], p["wood_dark"], skip={"-Y"}))
        yatak.extend(self._make_box_faces(x0 + 0.04, 0.34, z_ayak + 0.02, bw - 0.08, 0.24, uzunluk - 0.18, p["duvet"], "#CBD5E1", skip={"-Y"}))
        runner_renk = p["metal"] if gold else p["runner"]
        yatak.extend(self._make_box_faces(x0 + 0.02, 0.35, z_ayak + 0.12, bw - 0.04, 0.25, 0.46, runner_renk, "#475569", skip={"-Y"}))
        if yastik_say == 1:
            yatak.extend(self._make_box_faces(x0 + 0.14, 0.58, z_bas - 0.52, bw - 0.28, 0.16, 0.34, "#FFFFFF", "#CBD5E1", skip={"-Y"}))
        else:
            pw = (bw - 0.36) * 0.5
            yatak.extend(self._make_box_faces(x0 + 0.12, 0.58, z_bas - 0.52, pw, 0.16, 0.34, "#FFFFFF", "#CBD5E1", skip={"-Y"}))
            yatak.extend(self._make_box_faces(x0 + 0.24 + pw, 0.58, z_bas - 0.52, pw, 0.16, 0.34, "#FFFFFF", "#CBD5E1", skip={"-Y"}))
        self.rm_furniture.append(((x0 + x1) * 0.5, (z_ayak + z_bas) * 0.5, yatak))

    def _add_nightstand(self, cx, cz, p):
        komodin = []
        komodin.extend(self._make_cylinder(cx, cz, 0.0, 0.52, 0.24, 0.24, p["wood"], p["wood_dark"], sides=10))
        komodin.extend(self._make_cylinder(cx, cz, 0.52, 0.72, 0.07, 0.04, p["metal"], "#475569", sides=8))
        komodin.extend(self._make_cylinder(cx, cz, 0.72, 0.96, 0.15, 0.12, "#FFFBEB", "#CBD5E1", sides=10))
        self.rm_furniture.append((cx, cz, komodin))

    def _build_bathroom(self, oda, bx0, bz1, hw, hd, rh, p):
        """Odanın ön-sağ köşesine bölme duvarlı banyo ekler.

        Banyo alanı: x ∈ [bx0, hw], z ∈ [-hd, bz1]. Tek ve Çift kişilik odalarda duş kabini,
        Aile Odası ve Suit'te küvet bulunur.
        """
        # Fayans zemin (oda zemininin hemen üstünde, halıdan ayrı)
        bw, bd = hw - bx0, bz1 + hd
        for r in range(3):
            for c in range(3):
                x0 = bx0 + c * bw / 3
                z0 = -hd + r * bd / 3
                col = BANYO_RENK["fayans_a"] if (r + c) % 2 == 0 else BANYO_RENK["fayans_b"]
                self.rm_floor_polys.append(
                    self._make_floor_poly(
                        [(x0, 0.02, z0), (x0 + bw / 3, 0.02, z0), (x0 + bw / 3, 0.02, z0 + bd / 3), (x0, 0.02, z0 + bd / 3)],
                        col,
                        self._shade_hex(col, 0.88),
                    )
                )

        # Bölme duvarları maket evi gibi kesik ve kısa çizilir ki ne banyonun içi ne de
        # arkadaki yatak kapansın: kameraya bakan bölme çok alçak, arkada kalan biraz daha yüksek.
        kalinlik = 0.10
        kapi_genislik = 0.80
        arka_yukseklik = 1.10
        on_yukseklik = 0.30
        duvar = p["wall"]

        def bolme(x0, z0, dx, dz):
            arka = self._make_box_faces(x0, 0.0, z0, dx, arka_yukseklik, dz, duvar, "#94A3B8",
                                        skip={"-Y"}, face_colors={"+Y": p["wall_cut"]})
            on = self._make_box_faces(x0, 0.0, z0, dx, on_yukseklik, dz, p["wall_cut"], "#475569", skip={"-Y"})
            return arka, on

        # Banyo ile yatak bölümü arasındaki bölme (z = bz1), sol başında kapı boşluğu var
        tam, alt = bolme(bx0 + kapi_genislik, bz1 - kalinlik * 0.5, hw - bx0 - kapi_genislik, kalinlik)
        self.rm_partitions.append({"cx": (bx0 + kapi_genislik + hw) * 0.5, "cz": bz1, "eksen": "z",
                                   "deger": bz1, "banyo_tarafi": -1, "tam": tam, "alcak": alt})
        # Banyo ile çalışma masası arasındaki bölme (x = bx0)
        tam, alt = bolme(bx0 - kalinlik * 0.5, -hd, kalinlik, bd + kalinlik * 0.5)
        self.rm_partitions.append({"cx": bx0, "cz": (-hd + bz1) * 0.5, "eksen": "x",
                                   "deger": bx0, "banyo_tarafi": 1, "tam": tam, "alcak": alt})

        beyaz, krom = BANYO_RENK["seramik"], BANYO_RENK["krom"]
        ic_x0 = bx0 + kalinlik * 0.5

        # Lavabo dolabı + lavabo + ayna (x = bx0 bölmesine yaslı)
        lav_z0 = -hd + 0.10
        lavabo = []
        lavabo.extend(self._make_box_faces(ic_x0, 0.0, lav_z0, 0.48, 0.82, 0.62, p["wood"], p["wood_dark"], skip={"-Y"}))
        lavabo.extend(self._make_box_faces(ic_x0, 0.82, lav_z0, 0.50, 0.04, 0.64, "#E5E7EB", "#94A3B8", skip={"-Y"}))
        lavabo.extend(self._make_cylinder(ic_x0 + 0.26, lav_z0 + 0.31, 0.86, 0.92, 0.17, 0.19, beyaz, "#94A3B8",
                                          sides=10, top_color="#DCE3EA"))
        lavabo.extend(self._make_box_faces(ic_x0 + 0.01, 1.15, lav_z0 + 0.04, 0.03, 0.75, 0.54, "#CFE8F7", krom))
        self.rm_furniture.append((ic_x0 + 0.25, lav_z0 + 0.31, lavabo))

        # Klozet (sağ duvara yaslı, bölme kapısına yakın)
        kz = bz1 - 0.45
        klozet = []
        klozet.extend(self._make_box_faces(hw - 0.20, 0.0, kz - 0.22, 0.20, 0.80, 0.44, beyaz, "#94A3B8", skip={"-Y"}))
        klozet.extend(self._make_cylinder(hw - 0.46, kz, 0.0, 0.40, 0.17, 0.21, beyaz, "#94A3B8",
                                          sides=10, top_color="#E2E8F0"))
        self.rm_furniture.append((hw - 0.33, kz, klozet))

        if oda.tip in ("Aile Odası", "Suit"):
            # Küvet ön duvar boyunca
            kuvet = []
            kx0 = ic_x0 + 0.55
            kuvet.extend(self._make_box_faces(kx0, 0.0, -hd, hw - kx0, 0.58, 0.74, beyaz, "#94A3B8",
                                              skip={"-Y"}, face_colors={"+Y": "#EEF2F6"}))
            kuvet.extend(self._make_box_faces(kx0 + 0.08, 0.581, -hd + 0.08, hw - kx0 - 0.16, 0.001, 0.58,
                                              BANYO_RENK["su"], "#7DB7D6"))
            kuvet.extend(self._make_cylinder(hw - 0.18, -hd + 0.37, 0.58, 0.82, 0.03, 0.03, krom, "#64748B", sides=6))
            self.rm_furniture.append(((kx0 + hw) * 0.5, -hd + 0.37, kuvet))
        else:
            # Köşe duş kabini: zemin teknesi + iki cam panel + duş başlığı
            dx0 = hw - 0.90
            dus = []
            dus.extend(self._make_box_faces(dx0, 0.0, -hd, 0.90, 0.06, 0.90, "#F1F5F9", "#94A3B8", skip={"-Y"}))
            dus.extend(self._make_box_faces(dx0, 0.06, -hd + 0.88, 0.90, 1.30, 0.02, BANYO_RENK["cam"], "#7DB7D6"))
            dus.extend(self._make_box_faces(dx0, 0.06, -hd, 0.02, 1.30, 0.60, BANYO_RENK["cam"], "#7DB7D6"))
            dus.extend(self._make_cylinder(hw - 0.12, -hd + 0.12, 1.85, 2.05, 0.02, 0.02, krom, "#64748B", sides=6))
            dus.extend(self._make_cylinder(hw - 0.22, -hd + 0.22, 1.98, 2.02, 0.10, 0.10, krom, "#64748B", sides=8))
            self.rm_furniture.append((hw - 0.45, -hd + 0.45, dus))

    def _build_balcony(self, bx0, bx1, hd, wt, p, lux=False):
        """Odanın sol (pencere) tarafına ahşap zeminli, korkuluklu balkon ekler."""
        self.rm_balcony_slab = self._make_box_faces(
            bx0, -0.22, -hd - wt, bx1 - bx0, 0.22, self.rm_rd + 2 * wt, p["wall_cut"], "#334155", skip={"+Y", "-Y", "+X"}
        )
        dw = (bx1 - bx0) / 4.0
        for i in range(4):
            x0 = bx0 + i * dw
            col = p["deck_a"] if i % 2 == 0 else p["deck_b"]
            self.rm_balcony_floor.append(
                self._make_floor_poly(
                    [(x0, 0.0, -hd - wt), (x0 + dw, 0.0, -hd - wt), (x0 + dw, 0.0, hd + wt), (x0, 0.0, hd + wt)],
                    col,
                    self._shade_hex(col, 0.85),
                )
            )
        rc = p["railing"]
        cam, z_on, z_arka = BANYO_RENK["cam"], -hd - wt, hd + wt
        # Cam korkuluk (dış kenar + iki yan) ve üstünde ince tırabzan
        dis = self._make_box_faces(bx0 + 0.04, 0.0, z_on + 0.04, 0.04, 0.95, z_arka - z_on - 0.08, cam, "#7DB7D6", skip={"-Y"})
        dis.extend(self._make_box_faces(bx0 + 0.02, 0.95, z_on + 0.02, 0.08, 0.05, z_arka - z_on - 0.04, rc, "#0F172A", skip={"-Y"}))
        self.rm_balcony_blocks.append((bx0 + 0.06, 0.0, dis))
        for z0 in (z_on + 0.02, z_arka - 0.06):
            yan = self._make_box_faces(bx0 + 0.04, 0.0, z0, bx1 - bx0 - 0.04, 0.95, 0.04, cam, "#7DB7D6", skip={"-Y"})
            yan.extend(self._make_box_faces(bx0 + 0.04, 0.95, z0 - 0.02, bx1 - bx0 - 0.04, 0.05, 0.08, rc, "#0F172A", skip={"-Y"}))
            self.rm_balcony_blocks.append(((bx0 + bx1) * 0.5, z0, yan))

        # Yuvarlak masa ve iki sandalye (Suit'te daha büyük masa)
        tx, tz = (bx0 + bx1) * 0.5, 0.0
        r_masa = 0.52 if lux else 0.34
        masa = []
        masa.extend(self._make_cylinder(tx, tz, 0.0, 0.68, 0.06, 0.06, rc, "#0F172A", sides=8))
        masa.extend(self._make_cylinder(tx, tz, 0.68, 0.74, r_masa, r_masa, p["wood"], p["wood_dark"], sides=12, top_color="#F2EDE4"))
        self.rm_balcony_blocks.append((tx, tz, masa))

        for yon in (-1, 1):
            sz = tz + yon * (r_masa + 0.38)
            sandalye = self._make_box_faces(tx - 0.24, 0.0, sz - 0.22, 0.48, 0.44, 0.44, p["chair"], "#1E293B", skip={"-Y"})
            arka_z = sz + yon * 0.17
            sandalye.extend(self._make_box_faces(tx - 0.24, 0.44, arka_z - 0.05, 0.48, 0.42, 0.10, p["chair"], "#1E293B", skip={"-Y"}))
            self.rm_balcony_blocks.append((tx, sz, sandalye))

    # ------------------------------------------------------------------
    # Olaylar ve 2D Poligon Seçimi
    # ------------------------------------------------------------------
    def _bind_events(self):
        """Fare (tıklama, sürükleme, tekerlek) ve dokunmatik yüzey olaylarını bağlar."""
        self.canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_mouse_up)
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Leave>", self._on_mouse_leave)
        self.canvas.bind("<MouseWheel>", self._on_mouse_wheel)
        try:
            self.canvas.bind("<TouchpadScroll>", self._on_touchpad_scroll)
        except tk.TclError:
            pass
        self.canvas.bind("<Button-4>", lambda _e: self._zoom_by(-1.0))
        self.canvas.bind("<Button-5>", lambda _e: self._zoom_by(1.0))
        self.canvas.bind("<Configure>", self._on_resize)
        self.bind("<Destroy>", self._on_destroy)

    def _on_destroy(self, event):
        if event.widget is self:
            self.durdur()

    def baslat(self):
        """Çizim döngüsünü başlatır."""
        if not self._running:
            self._running = True
            self._son_imza = None  # ilk karede mutlaka çiz
            self._animate()

    def durdur(self):
        """Çizim döngüsünü durdurur (sahne görünmezken işlemci boşa kullanılmasın)."""
        self._running = False
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None

    @staticmethod
    def _point_in_poly(px, py, flat_pts):
        """Ekrandaki bir noktanın çokgenin içinde olup olmadığını döndürür (oda seçimi için)."""
        n = len(flat_pts) // 2
        if n < 3:
            return False
        xs = flat_pts[0::2]
        ys = flat_pts[1::2]
        if px < min(xs) or px > max(xs) or py < min(ys) or py > max(ys):
            return False
        inside = False
        j = n - 1
        for i in range(n):
            xi, yi = xs[i], ys[i]
            xj, yj = xs[j], ys[j]
            if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
                inside = not inside
            j = i
        return inside

    def _hit_room_at(self, mx, my):
        for entry, pts in reversed(self.room_hit_polys):
            if self._point_in_poly(mx, my, pts):
                return entry
        return None

    def _update_hover(self):
        """Fare kat planında hangi odanın üstündeyse onu vurgular."""
        if self.mode != "floor_plan" or self._transition or self.dragging or self.mouse_x < 0:
            self.hovered_room_no = None
            self.canvas.config(cursor="")
            self.canvas.itemconfigure(self.tip_bg, state="hidden")
            self.canvas.itemconfigure(self.tip_text, state="hidden")
            return

        hit = self._hit_room_at(self.mouse_x, self.mouse_y)
        if hit is None:
            self.hovered_room_no = None
            self.canvas.config(cursor="")
            self.canvas.itemconfigure(self.tip_bg, state="hidden")
            self.canvas.itemconfigure(self.tip_text, state="hidden")
            return

        oda = hit["oda"]
        status = hit["status"]
        self.hovered_room_no = oda.no

        if status == "musait":
            self.canvas.config(cursor="hand2")
            mesaj = f"Oda {oda.no} ({oda.tip}) • {oda.kapasite} Kişi • {para_formatla(oda.fiyat)}/gece — Seçmek için tıklayın"
            kenar = "#10B981"
        elif status == "dolu":
            self.canvas.config(cursor="X_cursor")
            mesaj = f"Oda {oda.no} ({oda.tip}) • DOLU — Seçilen tarihlerde tıklanamaz"
            kenar = "#EF4444"
        else:
            self.canvas.config(cursor="X_cursor")
            mesaj = f"Oda {oda.no} ({oda.tip}) • Kapasite {oda.kapasite} kişi (Seçilen: {self.search_kisi} kişi)"
            kenar = "#94A3B8"

        tahmini_w = max(250, len(mesaj) * 6 + 24)
        tx = min(max(12, self.mouse_x + 14), max(12, self.width - tahmini_w - 10))
        ty = max(56, self.mouse_y - 24)
        self.canvas.coords(self.tip_bg, tx, ty - 13, tx + tahmini_w, ty + 13)
        self.canvas.coords(self.tip_text, tx + 10, ty)
        self.canvas.itemconfigure(self.tip_bg, outline=kenar, state="normal")
        self.canvas.itemconfigure(self.tip_text, text=mesaj, state="normal")

    def _on_resize(self, event):
        self.width = max(160, event.width)
        self.height = max(160, event.height)

    def _on_mouse_move(self, event):
        self.mouse_x = event.x
        self.mouse_y = event.y

    def _on_mouse_leave(self, _event):
        self.mouse_x = -999
        self.mouse_y = -999

    def _on_mouse_down(self, event):
        if self._transition:
            return
        self.dragging = True
        self.camera_lerp_yaw = False
        self.last_mouse_x = event.x
        self.press_x = event.x
        self.press_y = event.y

    def _on_mouse_drag(self, event):
        self.mouse_x = event.x
        self.mouse_y = event.y
        if self.dragging and self.last_mouse_x is not None:
            dx = event.x - self.last_mouse_x
            self.yaw += dx * 0.009
            self.last_mouse_x = event.x

    def _on_mouse_up(self, event):
        """Sürükleme değil tıklamaysa altındaki müsait odayı seçer."""
        was_click = (
            self.press_x is not None
            and math.hypot(event.x - self.press_x, event.y - self.press_y) < 6.0
        )
        self.dragging = False
        self.last_mouse_x = None
        self.press_x = None
        self.press_y = None
        self.mouse_x = event.x
        self.mouse_y = event.y

        if was_click and self.mode == "floor_plan" and not self._transition:
            hit = self._hit_room_at(event.x, event.y)
            if hit is not None and hit["status"] == "musait":
                secilen_oda = hit["oda"]
                self.selected_room = secilen_oda
                if self.on_room_selected:
                    self.on_room_selected(secilen_oda)
                self.show_room_detail(secilen_oda, kat_planina_don=True, animate=True)

    def _on_mouse_wheel(self, event):
        self._zoom_by(-1.2 if event.delta > 0 else 1.2)

    def _on_touchpad_scroll(self, event):
        # macOS trackpad: iki parmakla kaydırma yakınlaştırır / uzaklaştırır.
        dy = touchpad_dy(event)
        if dy:
            self._zoom_by(-dy * 0.08)

    def _zoom_by(self, delta):
        if self._transition:
            return
        max_z = 48.0 if self.mode == "exterior" else 30.0
        self.goal_zoom = max(6.0, min(max_z, self.goal_zoom + delta))
        self.zoom = self.goal_zoom

    # ------------------------------------------------------------------
    # 3D çizim döngüsü (kameraya çok yakın yüzeylerin kırpılması + yakınlaşma geçişi)
    # ------------------------------------------------------------------
    def _animate(self):
        """Kamera geçişlerini ilerletir; sahne değiştiyse yeniden çizer (28 ms aralıkla)."""
        if not self._running:
            return

        if self.auto_rotate and not self.dragging and not self._transition:
            self.yaw += self.rot_speed

        lerp = 0.28 if self._transition else 0.18
        self.target_x += (self.goal_tx - self.target_x) * lerp
        self.target_y += (self.goal_ty - self.target_y) * lerp
        self.target_z += (self.goal_tz - self.target_z) * lerp
        self.pitch += (self.goal_pitch - self.pitch) * lerp
        self.zoom += (self.goal_zoom - self.zoom) * lerp
        if self.camera_lerp_yaw:
            self.yaw += (self.goal_yaw - self.yaw) * lerp
            if abs(self.goal_yaw - self.yaw) < 0.005:
                self.camera_lerp_yaw = False

        if self._transition:
            self._transition["frames"] += 1
            yakin = (
                abs(self.goal_zoom - self.zoom) < 0.35
                and abs(self.goal_tx - self.target_x) < 0.12
                and abs(self.goal_tz - self.target_z) < 0.12
            )
            if yakin or self._transition["frames"] >= self._transition["max_frames"]:
                self.finish_transition()

        # Sahne değişmediyse (kamera duruyor, fare oynamıyor) yeniden çizme.
        # Böylece durgun sahne işlemciyi neredeyse hiç kullanmaz. Oda durumları
        # gibi imzaya girmeyen değişiklikler için saniyede bir yine de çizilir.
        simdi = time.perf_counter()
        imza = self._sahne_imzasi()
        cizildi = False
        if imza != self._son_imza or simdi - self._son_cizim >= 1.0:
            self._render()
            self._son_imza = imza
            self._son_cizim = simdi
            cizildi = True
        fare = (self.mouse_x, self.mouse_y)
        if cizildi or fare != self._son_fare:
            self._update_hover()
            self._son_fare = fare
        self._anim_id = self.after(28, self._animate)

    def _sahne_imzasi(self):
        """Ekrandaki görüntüyü belirleyen durumun yuvarlanmış özeti.

        Kamera değerleri lerp ile hedefe sonsuza kadar çok küçük adımlarla yaklaştığı
        için yuvarlanır; gözle görülmeyecek farklar yeniden çizim tetiklemez.
        """
        return (
            round(self.yaw, 4), round(self.pitch, 4), round(self.zoom, 3), round(self.fov, 2),
            round(self.target_x, 3), round(self.target_y, 3), round(self.target_z, 3),
            self.width, self.height, self.mode, self.active_floor, self.detail_room,
            self.hovered_room_no, self.search_kisi, self.search_giris, self.search_cikis,
            self.dragging, bool(self._transition),
        )

    def _render(self):
        """Aktif görünümü bir kare olarak çizer.

        Her yüzeyin köşeleri kamera konumuna göre 2D ekrana izdüşürülür. Yüzeyler kameraya
        uzaklıklarına göre sıralanıp uzaktan yakına boyanır (ressam algoritması), böylece
        yakındaki cisimler uzaktakilerin önünde görünür.
        """
        cy = math.cos(self.yaw)
        sy = math.sin(self.yaw)
        cp = math.cos(self.pitch)
        sp = math.sin(self.pitch)
        zoom = self.zoom
        fov = self.fov
        tx, ty, tz = self.target_x, self.target_y, self.target_z
        hw_scr = self.width * 0.5
        hh_scr = self.height * 0.5

        cam_x = tx - zoom * cp * sy
        cam_z = tz - zoom * cp * cy

        coords_fn = self.canvas.coords
        cfg_fn = self.canvas.itemconfigure
        pool = self.poly_pool
        pool_len = len(pool)
        draw_idx = 0
        lbl_idx = 0
        self.room_hit_polys.clear()

        # Ufuk arka planı (yalnızca exterior modunda havada uçma hissini önler)
        if self.mode == "exterior":
            horizon_y = max(0.0, min(self.height, hh_scr + fov * math.tan(self.pitch) * 0.5 - 20.0))
            coords_fn(self.horizon_rect, 0, horizon_y, self.width, self.height)
            cfg_fn(self.horizon_rect, fill="#6396B5", state="normal")
        else:
            cfg_fn(self.horizon_rect, state="hidden")

        def emit_poly(pts, fill, outline):
            nonlocal draw_idx, pool_len
            if draw_idx >= pool_len:
                self._grow_poly_pool(pool_len + 200)
                pool_len = len(pool)
            pid = pool[draw_idx]
            coords_fn(pid, *pts)
            cfg_fn(pid, fill=fill, outline=outline, state="normal")
            draw_idx += 1

        def emit_label(sx, sy_p, text, fill):
            nonlocal lbl_idx
            if lbl_idx >= len(self.label_pool):
                self._grow_label_pool(len(self.label_pool) + 12)
            lid = self.label_pool[lbl_idx]
            coords_fn(lid, sx, sy_p)
            cfg_fn(lid, text=text, fill=fill, state="normal")
            lbl_idx += 1

        def project_pts(pts3d):
            """Yüzeyin köşelerini 2D ekran koordinatlarına çevirir; kameranın arkasında kalan kısmı kırpar.
            """
            z_min = 0.65
            cam_pts = []
            hepsi_disarida = True
            hepsi_iceride = True
            for x, y, z in pts3d:
                dx = x - tx
                dy = y - ty
                dz = z - tz
                x1 = dx * cy - dz * sy
                z1 = dx * sy + dz * cy
                z_cam = -dy * sp + z1 * cp + zoom
                y2 = dy * cp + z1 * sp
                cam_pts.append((x1, y2, z_cam))
                if z_cam > z_min:
                    hepsi_disarida = False
                else:
                    hepsi_iceride = False

            if hepsi_disarida:
                return None

            if not hepsi_iceride:
                clipped = []
                n = len(cam_pts)
                for i in range(n):
                    ax, ay, az = cam_pts[i]
                    bx, by, bz = cam_pts[(i + 1) % n]
                    a_in = az > z_min
                    b_in = bz > z_min
                    if a_in:
                        clipped.append((ax, ay, az))
                    if a_in != b_in:
                        t = (z_min - az) / (bz - az)
                        clipped.append((ax + (bx - ax) * t, ay + (by - ay) * t, z_min))
                if len(clipped) < 3:
                    return None
                cam_pts = clipped

            out = []
            for x1, y2, z_cam in cam_pts:
                sc = fov / z_cam
                out.append(hw_scr + x1 * sc)
                out.append(hh_scr - y2 * sc)
            return out

        def project_point(x, y, z):
            """Tek bir 3D noktayı 2D ekran koordinatına çevirir."""
            dx = x - tx
            dy = y - ty
            dz = z - tz
            x1 = dx * cy - dz * sy
            z1 = dx * sy + dz * cy
            z_cam = -dy * sp + z1 * cp + zoom
            if z_cam <= 0.65:
                return None
            y2 = dy * cp + z1 * sp
            sc = fov / z_cam
            return hw_scr + x1 * sc, hh_scr - y2 * sc

        def draw_face_list(face_list):
            for pts, d_fill, d_out in face_list:
                s_pts = project_pts(pts)
                if s_pts is None or len(s_pts) < 6:
                    continue
                sx0, sy0 = s_pts[0], s_pts[1]
                if (s_pts[2] - sx0) * (s_pts[5] - sy0) - (s_pts[3] - sy0) * (s_pts[4] - sx0) >= 0:
                    continue
                emit_poly(s_pts, d_fill, d_out)

        def draw_floor_list(floor_list):
            for pts, d_fill, d_out in floor_list:
                s_pts = project_pts(pts)
                if s_pts is not None and len(s_pts) >= 6:
                    emit_poly(s_pts, d_fill, d_out)

        def draw_main_hotel():
            """Ana binayı kameranın konumuna göre doğru sırayla çizer."""
            if cam_z >= -self.ext_hd:
                draw_face_list(self.ext_canopy_faces)
            for kat in self.ext_floors:
                draw_face_list(kat["body"])
                if cam_z < -self.ext_hd:
                    draw_face_list(kat["front"])
                if cam_z > self.ext_hd:
                    draw_face_list(kat["back"])
                if cam_x < -self.ext_hw:
                    draw_face_list(kat["left"])
                if cam_x > self.ext_hw:
                    draw_face_list(kat["right"])
                draw_face_list(kat["cornice"])
            draw_face_list(self.ext_roof_faces)
            if cam_z < -self.ext_hd:
                draw_face_list(self.ext_canopy_faces)

        def draw_side_building(b):
            draw_face_list(b["body"])
            if cam_z < b["z0"]:
                draw_face_list(b["front"])
            if cam_z > b["z1"]:
                draw_face_list(b["back"])
            if cam_x < b["x0"]:
                draw_face_list(b["left"])
            if cam_x > b["x1"]:
                draw_face_list(b["right"])
            draw_face_list(b["roof"])

        # ----- DAL A: GENİŞ RESORT & SAHİL DIŞ GÖRÜNÜMÜ -----
        if self.mode == "exterior":
            draw_floor_list(self.ext_ground_polys)

            render_queue = []
            render_queue.append(((-tx) * sy + (-tz) * cy, draw_main_hotel))
            for sb in self.ext_side_buildings:
                d_sb = (sb["cx"] - tx) * sy + (sb["cz"] - tz) * cy
                render_queue.append((d_sb, lambda b=sb: draw_side_building(b)))
            for px, pz, faces in self.ext_props:
                d_pr = (px - tx) * sy + (pz - tz) * cy
                render_queue.append((d_pr, lambda f=faces: draw_face_list(f)))

            render_queue.sort(key=lambda item: item[0], reverse=True)
            for _, draw_fn in render_queue:
                draw_fn()

        # ----- DAL B: KUŞ BAKIŞI KAT PLANI (KAPILAR + ASANSÖR) -----
        elif self.mode == "floor_plan":
            draw_face_list(self.fp_base_faces)
            draw_floor_list(self.fp_floor_polys)
            draw_face_list(self.fp_elevator_faces)

            ordered_rooms = sorted(
                self.fp_rooms,
                key=lambda r: (r["cx"] - tx) * sy + (r["cz"] - tz) * cy,
                reverse=True,
            )
            for r in ordered_rooms:
                s_floor = project_pts(r["floor_pts"])
                if s_floor is not None:
                    is_hover = self.hovered_room_no == r["oda"].no
                    fill = r["hover_fill"] if is_hover else r["day_fill"]
                    emit_poly(s_floor, fill, r["outline"])
                    self.room_hit_polys.append((r, s_floor))

                draw_face_list(r["faces"])

                pt = project_point(r["cx"], 0.45, r["cz"])
                if pt is not None:
                    oda = r["oda"]
                    if r["status"] == "musait":
                        durum_txt = t("3d_musait")
                        yazi_renk = "#065F46" if oda.tip != "Suit" else "#78350F"
                    elif r["status"] == "dolu":
                        durum_txt = t("3d_dolu")
                        yazi_renk = "#991B1B"
                    else:
                        durum_txt = t("3d_max", k=oda.kapasite)
                        yazi_renk = "#475569"
                    emit_label(pt[0], pt[1], f"{oda.no}\n{durum_txt}", yazi_renk)

        # ----- DAL C: TEK ODA 3D MODELİ (KESİK DUVARLAR) -----
        else:
            def draw_room_body():
                draw_face_list(self.rm_slab_faces)
                draw_floor_list(self.rm_floor_polys)

                hw = self.rm_rw * 0.5
                hd = self.rm_rd * 0.5
                vis = {
                    "back": cam_z < hd,
                    "front": cam_z > -hd,
                    "right": cam_x < hw,
                    "left": cam_x > -hw,
                }

                wall_q = []
                for wkey, is_vis in vis.items():
                    if is_vis:
                        cx, cz, w_faces = self.rm_wall_groups[wkey]
                        wall_q.append(((cx - cam_x) ** 2 + (cz - cam_z) ** 2, w_faces))
                for cx, cz, adj, c_faces in self.rm_corner_pillars.values():
                    if vis[adj[0]] or vis[adj[1]]:
                        wall_q.append(((cx - cam_x) ** 2 + (cz - cam_z) ** 2, c_faces))
                wall_q.sort(key=lambda item: item[0], reverse=True)
                for _, w_faces in wall_q:
                    draw_face_list(w_faces)

                # Banyo bölmeleri: kamera banyo tarafındaysa bölme arkada kalır (tam boy),
                # yatak tarafındaysa banyonun önünü kapatmasın diye alçak kesit çizilir.
                nesneler = list(self.rm_furniture)
                for b in self.rm_partitions:
                    kamera = cam_z if b["eksen"] == "z" else cam_x
                    banyo_tarafinda = (kamera - b["deger"]) * b["banyo_tarafi"] > 0
                    nesneler.append((b["cx"], b["cz"], b["tam"] if banyo_tarafinda else b["alcak"]))

                ordered_f = sorted(
                    nesneler,
                    key=lambda b: (b[0] - tx) * sy + (b[1] - tz) * cy,
                    reverse=True,
                )
                for _, _, faces in ordered_f:
                    draw_face_list(faces)

            def draw_balcony():
                draw_face_list(self.rm_balcony_slab)
                draw_floor_list(self.rm_balcony_floor)
                ordered_b = sorted(
                    self.rm_balcony_blocks,
                    key=lambda b: (b[0] - tx) * sy + (b[1] - tz) * cy,
                    reverse=True,
                )
                for _, _, faces in ordered_b:
                    draw_face_list(faces)

            if self.rm_balcony_slab:
                if cam_x > -self.rm_rw * 0.5:
                    draw_balcony()
                    draw_room_body()
                else:
                    draw_room_body()
                    draw_balcony()
            else:
                draw_room_body()

            for lx, ly, lz, metin, kosul in self.rm_labels:
                if kosul == "balkon" and cam_x > -self.rm_rw * 0.5:
                    continue
                lp = project_point(lx, ly, lz)
                if lp is not None:
                    emit_label(lp[0], lp[1], metin, "#334155")

        if draw_idx < self.prev_drawn:
            for i in range(draw_idx, self.prev_drawn):
                cfg_fn(pool[i], state="hidden")
        self.prev_drawn = draw_idx

        if lbl_idx < self.prev_labels:
            for i in range(lbl_idx, self.prev_labels):
                cfg_fn(self.label_pool[i], state="hidden")
        self.prev_labels = lbl_idx

        if self.mode == "exterior":
            hud = t("3d_genel")
        elif self.mode == "floor_plan":
            hud = t(
                "3d_kat_plani",
                kat=self.active_floor,
                giris=self.search_giris.strftime("%d.%m.%Y"),
                cikis=self.search_cikis.strftime("%d.%m.%Y"),
                kisi=self.search_kisi,
            )
        else:
            o = self.detail_room
            hud = t(
                "3d_oda_detay",
                no=o.no,
                tip=oda_tipi_metni(o.tip),
                kisi=o.kapasite,
                fiyat=para_formatla(o.fiyat),
            )

        cfg_fn(self.hud_text, text=hud)
        self.canvas.coords(self.hud_bg, 12, 12, max(280, min(self.width - 170, len(hud) * 7 + 34)), 38)
