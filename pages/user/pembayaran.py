
import flet as ft


# ==============================
# WARNA APLIKASI
# ==============================

WARNA_BG = "#F7F5F0"
WARNA_CARD = "#FFFFFF"
WARNA_PRIMARY = "#800000"
WARNA_PRIMARY_SOFT = "#F3E5E5"
WARNA_BORDER = "#E5E0D8"
WARNA_TEXT = "#1C1917"
WARNA_MUTED = "#78716C"
WARNA_SUCCESS = "#15803D"


def format_rupiah(angka):
    return f"Rp {int(angka):,}".replace(",", ".")


def cari_menu(daftar_menu, menu_id):
    if isinstance(daftar_menu, dict):
        menu = daftar_menu.get(menu_id)
        if menu is None:
            menu = daftar_menu.get(str(menu_id))
        if menu is not None:
            return menu
        data_menu = daftar_menu.values()
    else:
        data_menu = daftar_menu

    for menu in data_menu:
        if str(menu.get("id", menu.get("menu_id"))) == str(menu_id):
            return menu

    return None


def tampilkan_pembayaran(
    keranjang,
    daftar_menu,
    on_kembali=None,
    on_selesai=None
):
    # ==============================
    # DATA PESANAN
    # ==============================

    daftar_item = []
    subtotal = 0
    jumlah_item = 0

    for menu_id, jumlah in keranjang.items():
        menu = cari_menu(daftar_menu, menu_id)

        if menu is None:
            continue

        jumlah = int(jumlah)

        if jumlah <= 0:
            continue

        harga = menu.get("harga", menu.get("price", 0))

        if isinstance(harga, str):
            harga = (
                harga.replace("Rp", "")
                .replace(".", "")
                .replace(",", "")
                .strip()
            )

        harga = int(harga)

        total_item = harga * jumlah
        subtotal += total_item
        jumlah_item += jumlah

        daftar_item.append({
            "id": menu.get("id", menu_id),
            "nama": menu.get(
                "nama",
                menu.get("nama_menu", menu.get("name", "Menu"))
            ),
            "harga": harga,
            "jumlah": jumlah,
            "total": total_item
        })

    total_bayar = subtotal

    # ==============================
    # STATE PEMBAYARAN
    # ==============================

    metode = {"value": "Tunai"}

    nominal_tunai = ft.TextField(
        label="Nominal uang diterima",
        hint_text="Contoh: 100000",
        keyboard_type=ft.KeyboardType.NUMBER,
        border_radius=10,
        border_color=WARNA_BORDER,
        focused_border_color=WARNA_PRIMARY,
    )

    teks_kembalian = ft.Text(
        "Rp 0",
        size=20,
        weight=ft.FontWeight.BOLD,
        color=WARNA_SUCCESS
    )

    pesan_error = ft.Text(
        "",
        color="#DC2626",
        size=12
    )

    area_metode = ft.Column(spacing=10)

    area_detail = ft.Column(spacing=10)

    root = ft.Container(
        expand=True,
        bgcolor=WARNA_BG,
        padding=16
    )

    # ==============================
    # HITUNG KEMBALIAN
    # ==============================

    def hitung_kembalian(e=None):
        try:
            nominal = int(nominal_tunai.value or 0)
        except ValueError:
            nominal = 0

        kembalian = nominal - total_bayar

        teks_kembalian.value = format_rupiah(
            max(0, kembalian)
        )

        teks_kembalian.update()

    nominal_tunai.on_change = hitung_kembalian

    # ==============================
    # PILIH METODE PEMBAYARAN
    # ==============================

    def buat_kartu_metode(nama, ikon, deskripsi):
        aktif = metode["value"] == nama

        return ft.Container(
            padding=14,
            border_radius=12,
            bgcolor=WARNA_PRIMARY_SOFT if aktif else WARNA_CARD,
            border=ft.Border.all(
                2 if aktif else 1,
                WARNA_PRIMARY if aktif else WARNA_BORDER
            ),
            content=ft.Row(
                spacing=12,
                controls=[
                    ft.Icon(
                        ikon,
                        color=WARNA_PRIMARY,
                        size=27
                    ),
                    ft.Column(
                        expand=True,
                        spacing=3,
                        controls=[
                            ft.Text(
                                nama,
                                weight=ft.FontWeight.BOLD,
                                color=WARNA_TEXT,
                                size=15
                            ),
                            ft.Text(
                                deskripsi,
                                color=WARNA_MUTED,
                                size=11
                            )
                        ]
                    ),
                    ft.Icon(
                        ft.Icons.RADIO_BUTTON_CHECKED
                        if aktif else ft.Icons.RADIO_BUTTON_UNCHECKED,
                        color=WARNA_PRIMARY if aktif else WARNA_MUTED
                    )
                ]
            )
        )

    def pilih_metode(nama):
        metode["value"] = nama
        pesan_error.value = ""
        render()

    # ==============================
    # TAMPILKAN DETAIL METODE
    # ==============================

    def render_detail_metode():
        area_detail.controls.clear()

        if metode["value"] == "Tunai":

            area_detail.controls.extend([
                ft.Text(
                    "Pembayaran Tunai",
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color=WARNA_TEXT
                ),

                ft.Container(
                    bgcolor=WARNA_CARD,
                    padding=14,
                    border_radius=12,
                    content=ft.Column(
                        spacing=12,
                        controls=[
                            ft.Text(
                                "Total yang harus dibayar",
                                color=WARNA_MUTED,
                                size=12
                            ),
                            ft.Text(
                                format_rupiah(total_bayar),
                                size=22,
                                weight=ft.FontWeight.BOLD,
                                color=WARNA_PRIMARY
                            ),
                            nominal_tunai,
                            ft.Divider(color=WARNA_BORDER),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(
                                        "Uang Kembalian",
                                        color=WARNA_TEXT
                                    ),
                                    teks_kembalian
                                ]
                            )
                        ]
                    )
                )
            ])

        else:

            area_detail.controls.extend([
                ft.Text(
                    "Pembayaran QRIS",
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color=WARNA_TEXT
                ),

                ft.Container(
                    bgcolor=WARNA_CARD,
                    padding=20,
                    border_radius=12,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                        controls=[
                            ft.Image(
                                src="qris.jpeg",
                                width=360,
                                height=360,
                                fit=ft.BoxFit.CONTAIN
                            ),
                            ft.Text(
                                "Pembayaran melalui QRIS",
                                size=16,
                                weight=ft.FontWeight.BOLD
                            ),
                            ft.Text(
                                "Silakan scan kode QRIS resmi "
                                "milik restoran untuk membayar.",
                                size=12,
                                color=WARNA_MUTED,
                                text_align=ft.TextAlign.CENTER
                            ),
                            ft.Divider(color=WARNA_BORDER),
                            ft.Text(
                                format_rupiah(total_bayar),
                                size=24,
                                weight=ft.FontWeight.BOLD,
                                color=WARNA_PRIMARY
                            ),
                            ft.Text(
                                "Pastikan nominal pembayaran sesuai.",
                                size=11,
                                color=WARNA_MUTED
                            )
                        ]
                    )
                )
            ])

    # ==============================
    # SELESAIKAN PEMBAYARAN
    # ==============================

    def konfirmasi_pembayaran(e):
        if not daftar_item:
            pesan_error.value = "Pesanan tidak ditemukan."
            pesan_error.update()
            return

        data_pembayaran = {
            "items": daftar_item,
            "jumlah_item": jumlah_item,
            "subtotal": subtotal,
            "total": total_bayar,
            "metode": metode["value"],
        }

        if metode["value"] == "Tunai":

            try:
                nominal = int(nominal_tunai.value or 0)
            except ValueError:
                nominal = 0

            if nominal < total_bayar:
                pesan_error.value = (
                    "Nominal uang tidak mencukupi!"
                )
                pesan_error.update()
                return

            data_pembayaran["uang_diterima"] = nominal
            data_pembayaran["kembalian"] = nominal - total_bayar

        else:
            # QRIS belum terhubung dengan payment gateway.
            # Konfirmasi ini hanya mencatat pilihan metode.
            data_pembayaran["status"] = "Menunggu verifikasi QRIS"

        if on_selesai:
            try:
                on_selesai(data_pembayaran)
            except ValueError as err:
                pesan_error.value = str(err)
                pesan_error.update()
                return

    # ==============================
    # RENDER HALAMAN
    # ==============================

    def render():

        area_metode.controls = [
            ft.GestureDetector(
                content=buat_kartu_metode(
                    "Tunai",
                    ft.Icons.PAYMENTS,
                    "Bayar menggunakan uang tunai"
                ),
                on_tap=lambda e: pilih_metode("Tunai")
            ),
            ft.GestureDetector(
                content=buat_kartu_metode(
                    "QRIS",
                    ft.Icons.QR_CODE,
                    "Scan QR menggunakan aplikasi pembayaran"
                ),
                on_tap=lambda e: pilih_metode("QRIS")
            )
        ]

        render_detail_metode()

        daftar_ringkasan = []

        for item in daftar_item:
            daftar_ringkasan.append(
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=2,
                            expand=True,
                            controls=[
                                ft.Text(
                                    item["nama"],
                                    weight=ft.FontWeight.W_600,
                                    color=WARNA_TEXT
                                ),
                                ft.Text(
                                    f'{item["jumlah"]} x '
                                    f'{format_rupiah(item["harga"])}',
                                    size=11,
                                    color=WARNA_MUTED
                                )
                            ]
                        ),
                        ft.Text(
                            format_rupiah(item["total"]),
                            weight=ft.FontWeight.BOLD,
                            color=WARNA_TEXT
                        )
                    ]
                )
            )

        root.content = ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=14,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.TextButton(
                            "← Kembali",
                            on_click=lambda e: (
                                on_kembali() if on_kembali else None
                            )
                        ),
                        ft.Text(
                            "Pembayaran",
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color=WARNA_TEXT
                        ),
                        ft.Container(width=65)
                    ]
                ),

                ft.Container(
                    bgcolor=WARNA_CARD,
                    border_radius=12,
                    padding=15,
                    content=ft.Column(
                        spacing=12,
                        controls=[
                            ft.Text(
                                "Ringkasan Pesanan",
                                size=16,
                                weight=ft.FontWeight.BOLD
                            ),
                            *daftar_ringkasan,
                            ft.Divider(color=WARNA_BORDER),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text("Jumlah Item"),
                                    ft.Text(
                                        str(jumlah_item),
                                        weight=ft.FontWeight.BOLD
                                    )
                                ]
                            ),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(
                                        "Total Pembayaran",
                                        weight=ft.FontWeight.BOLD
                                    ),
                                    ft.Text(
                                        format_rupiah(total_bayar),
                                        size=20,
                                        weight=ft.FontWeight.BOLD,
                                        color=WARNA_PRIMARY
                                    )
                                ]
                            )
                        ]
                    )
                ),

                ft.Text(
                    "Pilih Metode Pembayaran",
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color=WARNA_TEXT
                ),

                area_metode,

                area_detail,

                pesan_error,

                ft.Button(
                    "Konfirmasi Pembayaran",
                    width=float("inf"),
                    bgcolor=WARNA_PRIMARY,
                    color="white",
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=10),
                        padding=15
                    ),
                    on_click=konfirmasi_pembayaran
                )
            ]
        )

    render()

    return root
