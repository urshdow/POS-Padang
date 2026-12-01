import flet as ft
from services.database import ambil_menu

RESTORAN_AKTIF = {
    "id": "R01",
    "nama": "Warung Padang Sederhana",
    "kategori": "Masakan Padang",
    "rating": "4.8",
    "koordinat": (-7.9797, 112.6304),
    "menu": [
        {"id": "M01", "nama": "Rendang Daging", "kategori": "Daging", "harga": 22000, "gambar": "Menu/rendang.jpg"},
        {"id": "M02", "nama": "Ayam Pop", "kategori": "Ayam", "harga": 20000, "gambar": "Menu/ayampop.jpg"},
        {"id": "M03", "nama": "Dendeng Batokok", "kategori": "Daging", "harga": 21000, "gambar": "Menu/dendengbatokok.jpg"},
        {"id": "M04", "nama": "Gulai Kepala Kakap", "kategori": "Ikan", "harga": 35000, "gambar": "Menu/gulaikepalakakap.jpg"},
        {"id": "M05", "nama": "Telur Barendo", "kategori": "Telur", "harga": 10000, "gambar": "Menu/telurbarendo.jpg"},
        {"id": "M06", "nama": "Gulai Tunjang", "kategori": "Daging", "harga": 25000, "gambar": "Menu/gulaitunjang.jpg"},
        {"id": "M07", "nama": "Ayam Goreng Lengkuas", "kategori": "Ayam", "harga": 20000, "gambar": "Menu/ayamgoreng.jpg"},
        {"id": "M08", "nama": "Ayam Gulai", "kategori": "Ayam", "harga": 22000, "gambar": "Menu/ayamgulai.jpg"},
        {"id": "M09", "nama": "Ayam Bakar", "kategori": "Ayam", "harga": 22000, "gambar": "Menu/ayambakar.jpg"},
        {"id": "M010", "nama": "Gulai Otak", "kategori": "Daging", "harga": 26000, "gambar": "Menu/gulaiotak.jpg"},
        {"id": "M011", "nama": "Paru Goreng", "kategori": "Daging", "harga": 20000, "gambar": "Menu/parugoreng.jpeg"},
        {"id": "M012", "nama": "Sate Padang", "kategori": "Daging", "harga": 25000, "gambar": "Menu/satepadang.jpg"},
        {"id": "M013", "nama": "Udang Balado", "kategori": "Ikan", "harga": 30000, "gambar": "Menu/udangbalado.jpg"},
        {"id": "M014", "nama": "Udang Goreng Tepung", "kategori": "Ikan", "harga": 28000, "gambar": "Menu/udanggoreng.jpg"},
        {"id": "M015", "nama": "Cumi Goreng Tepung", "kategori": "Ikan", "harga": 30000, "gambar": "Menu/cumigoreng.jpg"},
        {"id": "M016", "nama": "Cumi Gulai", "kategori": "Ikan", "harga": 32000, "gambar": "Menu/gulaicumi.jpg"},
        {"id": "M017", "nama": "Ikan Bakar", "kategori": "Ikan", "harga": 35000, "gambar": "Menu/ikanbakar.jpg"},
        {"id": "M018", "nama": "Telur Balado", "kategori": "Telur", "harga": 10000, "gambar": "Menu/telurbalado.jpg"},
        {"id": "M019", "nama": "Telur Gulai", "kategori": "Telur", "harga": 13000, "gambar": "Menu/telurgulai.jpg"},
        {"id": "M020", "nama": "Perkedel Kentang", "kategori": "Pelengkap", "harga": 8000, "gambar": "Menu/perkedel.jpg"},
        {"id": "M021", "nama": "Daun Singkong Rebus & Gulai Nangka", "kategori": "Pelengkap", "harga": 12000, "gambar": "Menu/sayur.jpg"},
        {"id": "M022", "nama": "Terong Balado", "kategori": "Pelengkap", "harga": 10000, "gambar": "Menu/terongbalado.jpg"},
        {"id": "M023", "nama": "Jengkol Balado", "kategori": "Pelengkap", "harga": 12000, "gambar": "Menu/jengkolbalado.jpg"},
        {"id": "M024", "nama": "Sambal Hijau & Sambal Merah", "kategori": "Pelengkap", "harga": 5000, "gambar": "Menu/sambal.jpg"},
        {"id": "M025", "nama": "Es Teh Manis", "kategori": "Minuman", "harga": 8000, "gambar": "Menu/esteh.jpg"},
        {"id": "M026", "nama": "Es Jeruk", "kategori": "Minuman", "harga": 10000, "gambar": "Menu/esjeruk.jpg"},
        {"id": "M027", "nama": "Es Campur", "kategori": "Minuman", "harga": 15000, "gambar": "Menu/escampur.jpg"},
        {"id": "M028", "nama": "Teh Panas", "kategori": "Minuman", "harga": 5000, "gambar": "Menu/tehpanas.jpg"},
        {"id": "M029", "nama": "Jeruk Panas", "kategori": "Minuman", "harga": 8000, "gambar": "Menu/jerukpanas.jpg"},
        {"id": "M030", "nama": "Kopi Hitam", "kategori": "Minuman", "harga": 10000, "gambar": "Menu/kopihitam.jpg"}
    ],
}

# Palet warna menyesuaikan hierarki gambar pertama
WARNA_BG = "#f7f5f0"          # Latar belakang halaman (krem sangat terang)
WARNA_CARD = "#ffffff"        # Permukaan kartu putih bersih
WARNA_BORDER = "#e5e0d8"      # Garis tepi halus kartu
WARNA_PRIMARY = "#d95d39"     # Aksen utama terakota/oranye bata
WARNA_PRIMARY_SOFT = "#faece6"# Latar ikon/badge lembut
WARNA_TEXT_DARK = "#1c1917"   # Teks utama gelap
WARNA_TEXT_MUTED = "#78716c"  # Teks sekunder abu-abu hangat


def buat_beranda_user(on_checkout=None, keranjang_awal=None):
    daftar_menu = ambil_menu()
    RESTORAN_AKTIF["menu"] = daftar_menu
    menu_by_id = {str(m["id"]): m for m in daftar_menu}

    kategori_aktif = "Semua"
    keranjang = {}
    if keranjang_awal:
        for mid, qty in keranjang_awal.items():
            m = menu_by_id.get(str(mid))
            if m and m.get("stok", 0) > 0 and int(qty) > 0:
                keranjang[str(mid)] = min(int(qty), int(m["stok"]))

    daftar_kartu_menu = ft.Column(spacing=10)
    baris_kategori = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=8)

    teks_ringkasan = ft.Text(
        "0 item  •  Total: Rp 0",
        size=13,
        weight=ft.FontWeight.BOLD,
        color=WARNA_TEXT_DARK,
    )

    def hitung_ringkasan():
        total_item = sum(keranjang.values())
        subtotal = 0
        for item in daftar_menu:
            jumlah = keranjang.get(str(item["id"]), 0)
            subtotal += item["harga"] * jumlah

        total_bayar = subtotal if total_item > 0 else 0
        teks_ringkasan.value = (
            f"{total_item} item  •  Subtotal Rp {subtotal:,}\n"
            f"Total: Rp {total_bayar:,}"
        )

    def ubah_jumlah(menu_id, delta):
        menu = menu_by_id.get(str(menu_id))
        stok = int(menu.get("stok", 0)) if menu else 0
        jumlah_baru = keranjang.get(str(menu_id), 0) + delta
        if jumlah_baru <= 0:
            keranjang.pop(str(menu_id), None)
        else:
            if jumlah_baru > stok:
                jumlah_baru = stok
            if jumlah_baru > 0:
                keranjang[str(menu_id)] = jumlah_baru
        hitung_ringkasan()
        perbarui_daftar_menu(input_cari.value)
        daftar_kartu_menu.update()
        teks_ringkasan.update()

    def perbarui_daftar_menu(kata_kunci=""):
        daftar_kartu_menu.controls.clear()
        kata_kunci = kata_kunci.lower().strip()

        for menu in daftar_menu:
            cocok_kategori = (
                kategori_aktif == "Semua" or menu["kategori"] == kategori_aktif
            )
            cocok_nama = (
                kata_kunci in menu["nama"].lower()
                or kata_kunci in menu["kategori"].lower()
            )

            if cocok_kategori and cocok_nama:
                menu_id = str(menu["id"])
                jumlah = keranjang.get(menu_id, 0)
                stok = int(menu.get("stok", 0))
                habis = stok <= 0

                thumbnail = (
                    ft.Image(
                        src=menu["gambar"],
                        width=46,
                        height=46,
                        fit=ft.BoxFit.COVER,
                    )
                    if menu.get("gambar")
                    else ft.Icon(ft.Icons.RESTAURANT_MENU, color=WARNA_PRIMARY, size=22)
                )

                kartu = ft.Container(
                    bgcolor=WARNA_CARD,
                    border=ft.Border.all(1, WARNA_BORDER),
                    border_radius=14,
                    padding=14,
                    opacity=0.6 if habis else 1.0,
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(
                                spacing=12,
                                expand=True,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Container(
                                        width=46,
                                        height=46,
                                        bgcolor=WARNA_PRIMARY_SOFT,
                                        border_radius=12,
                                        alignment=ft.Alignment.CENTER,
                                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                                        content=thumbnail,
                                    ),
                                    ft.Column(
                                        spacing=3,
                                        expand=True,
                                        controls=[
                                            ft.Row(
                                                spacing=6,
                                                controls=[
                                                    ft.Container(
                                                        bgcolor="#f3efe9",
                                                        padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                                                        border_radius=6,
                                                        content=ft.Text(
                                                            menu["kategori"],
                                                            size=10,
                                                            weight=ft.FontWeight.W_600,
                                                            color=WARNA_TEXT_MUTED,
                                                        ),
                                                    ),
                                                    ft.Container(
                                                        bgcolor="#FEE2E2" if habis else "#DCFCE7",
                                                        padding=ft.Padding.symmetric(horizontal=7, vertical=2),
                                                        border_radius=6,
                                                        content=ft.Text(
                                                            "Habis" if habis else f"Stok: {stok}",
                                                            size=10,
                                                            weight=ft.FontWeight.W_600,
                                                            color="#DC2626" if habis else "#15803D",
                                                        ),
                                                    ),
                                                ],
                                            ),
                                            ft.Text(
                                                menu["nama"],
                                                size=15,
                                                weight=ft.FontWeight.BOLD,
                                                color=WARNA_TEXT_DARK,
                                            ),
                                            ft.Text(
                                                f"Rp {menu['harga']:,}",
                                                size=13,
                                                weight=ft.FontWeight.BOLD,
                                                color=WARNA_PRIMARY,
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Row(
                                spacing=4,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.IconButton(
                                        icon=ft.Icons.REMOVE_CIRCLE_OUTLINE,
                                        icon_color=WARNA_TEXT_MUTED if jumlah == 0 else WARNA_PRIMARY,
                                        disabled=jumlah == 0,
                                        on_click=lambda e, mid=menu_id: ubah_jumlah(mid, -1),
                                    ),
                                    ft.Text(
                                        str(jumlah),
                                        size=14,
                                        weight=ft.FontWeight.BOLD,
                                        color=WARNA_TEXT_DARK,
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.ADD_CIRCLE_OUTLINE,
                                        icon_color=WARNA_TEXT_MUTED if (habis or jumlah >= stok) else WARNA_PRIMARY,
                                        disabled=habis or jumlah >= stok,
                                        on_click=lambda e, mid=menu_id: ubah_jumlah(mid, 1),
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
                daftar_kartu_menu.controls.append(kartu)

        if not daftar_kartu_menu.controls:
            daftar_kartu_menu.controls.append(
                ft.Text(
                    "Menu tidak ditemukan.",
                    color=WARNA_TEXT_MUTED,
                    italic=True,
                )
            )

    # Header informasi restoran
    header_resto = ft.Container(
        bgcolor=WARNA_CARD,
        border=ft.Border.all(1, WARNA_BORDER),
        border_radius=14,
        padding=14,
        content=ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    width=50,
                    height=50,
                    bgcolor=WARNA_PRIMARY,
                    border_radius=12,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        ft.Icons.STOREFRONT,
                        color="white",
                        size=26,
                    ),
                ),
                ft.Column(
                    spacing=3,
                    expand=True,
                    controls=[
                        ft.Text(
                            RESTORAN_AKTIF["nama"],
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=WARNA_TEXT_DARK,
                        ),
                        ft.Row(
                            spacing=5,
                            controls=[
                                ft.Text(
                                    RESTORAN_AKTIF["kategori"],
                                    size=12,
                                    color=WARNA_TEXT_MUTED,
                                ),
                                ft.Text("•", size=12, color=WARNA_TEXT_MUTED),
                                ft.Icon(ft.Icons.STAR, color="#eab308", size=14),
                                ft.Text(
                                    RESTORAN_AKTIF["rating"],
                                    size=12,
                                    weight=ft.FontWeight.W_500,
                                    color="#15803d",
                                ),
                            ],
                        ),
                    ],
                ),
            ],
        ),
    )

    # Kotak pencarian menu
    input_cari = ft.TextField(
        hint_text="Cari menu makanan...",
        hint_style=ft.TextStyle(color=WARNA_TEXT_MUTED, size=14),
        prefix_icon=ft.Icons.SEARCH,
        border_radius=12,
        bgcolor=WARNA_CARD,
        border_color=WARNA_BORDER,
        focused_border_color=WARNA_PRIMARY,
        color=WARNA_TEXT_DARK,
        on_change=lambda e: (
            perbarui_daftar_menu(e.control.value),
            daftar_kartu_menu.update(),
        ),
    )

    # Filter kategori menu (ambil kategori standar + kategori tambahan dari SQLite)
    daftar_kategori = ["Semua", "Daging", "Ayam", "Ikan", "Telur", "Pelengkap", "Minuman"]
    for m in daftar_menu:
        if m["kategori"] and m["kategori"] not in daftar_kategori:
            daftar_kategori.append(m["kategori"])

    def render_kategori():
        baris_kategori.controls = [
            ft.Button(
                kat,
                bgcolor=WARNA_PRIMARY if kat == kategori_aktif else WARNA_CARD,
                color="white" if kat == kategori_aktif else WARNA_TEXT_DARK,
                elevation=0,
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=10),
                    side=ft.BorderSide(
                        1, WARNA_PRIMARY if kat == kategori_aktif else WARNA_BORDER
                    ),
                ),
                on_click=lambda e, k=kat: pilih_kategori(k),
            )
            for kat in daftar_kategori
        ]

    def pilih_kategori(kat):
        nonlocal kategori_aktif
        kategori_aktif = kat
        render_kategori()
        perbarui_daftar_menu(input_cari.value)
        baris_kategori.update()
        daftar_kartu_menu.update()

    # Bar ringkasan pesanan di bawah
    bar_pesanan = ft.Container(
        bgcolor=WARNA_CARD,
        border=ft.Border.all(1, WARNA_BORDER),
        border_radius=14,
        padding=14,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(expand=True, content=teks_ringkasan),
                ft.Button(
                    "Pesan",
                    bgcolor=WARNA_PRIMARY,
                    color="white",
                    elevation=0,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=10),
                        padding=ft.Padding.symmetric(horizontal=20, vertical=12),
                    ),
                    on_click=lambda e: on_checkout(keranjang) if on_checkout else None,
                ),
            ],
        ),
    )

    render_kategori()
    hitung_ringkasan()
    perbarui_daftar_menu()

    return ft.Container(
        expand=True,
        bgcolor=WARNA_BG,
        padding=14,
        content=ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=14,
            controls=[
                header_resto,
                input_cari,
                baris_kategori,
                ft.Text(
                    "Daftar Menu",
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color=WARNA_TEXT_DARK,
                ),
                daftar_kartu_menu,
                bar_pesanan,
            ],
        ),
    )