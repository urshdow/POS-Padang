import flet as ft

from . import (
    ACCENT_GOLD,
    ACCENT_GREEN,
    BG_CARD,
    BORDER_COLOR,
    PRIMARY,
    PRIMARY_HOVER,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    buat_header_halaman,
    buat_tag,
)
from services.database import ambil_ringkasan_keuangan
from services.export_excel import export_laporan_penjualan


def buat_halaman_keuangan(on_back=None, on_export_excel=None):
    notif = ft.Text("", size=11, color=ACCENT_GREEN)
    wadah_konten = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=10)

    def muat_data():
        data = ambil_ringkasan_keuangan()
        wadah_konten.controls = [
            ft.Row(
                spacing=8,
                controls=[
                    ft.Container(
                        expand=True,
                        bgcolor=BG_CARD,
                        border_radius=14,
                        border=ft.Border.all(1, BORDER_COLOR),
                        padding=12,
                        content=ft.Column(
                            spacing=3,
                            controls=[
                                ft.Text("Pendapatan Hari Ini", size=11, color=TEXT_SECONDARY),
                                ft.Text(
                                    f"Rp {data['pendapatan_hari_ini']:,}",
                                    size=16,
                                    weight=ft.FontWeight.BOLD,
                                    color=PRIMARY,
                                ),
                                ft.Text(
                                    f"{data['order_hari_ini']} order selesai",
                                    size=10,
                                    color=TEXT_SECONDARY,
                                ),
                            ],
                        ),
                    ),
                    ft.Container(
                        expand=True,
                        bgcolor=BG_CARD,
                        border_radius=14,
                        border=ft.Border.all(1, BORDER_COLOR),
                        padding=12,
                        content=ft.Column(
                            spacing=3,
                            controls=[
                                ft.Text("Total Pendapatan", size=11, color=TEXT_SECONDARY),
                                ft.Text(
                                    f"Rp {data['total_pendapatan']:,}",
                                    size=16,
                                    weight=ft.FontWeight.BOLD,
                                    color=ACCENT_GREEN,
                                ),
                                ft.Text(
                                    f"{data['total_order_selesai']} selesai • {data['pesanan_aktif']} aktif",
                                    size=10,
                                    color=TEXT_SECONDARY,
                                ),
                            ],
                        ),
                    ),
                ],
            ),
            ft.Container(
                bgcolor=BG_CARD,
                border_radius=14,
                border=ft.Border.all(1, BORDER_COLOR),
                padding=12,
                content=ft.Column(
                    spacing=8,
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text("Analisis Penjualan", size=14, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                                buat_tag("Live SQLite", "#DCFCE7", ACCENT_GREEN),
                            ],
                        ),
                        ft.Divider(height=1, color=BORDER_COLOR),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text("Menu Terlaris", size=12, color=TEXT_SECONDARY),
                                ft.Text(
                                    data["menu_terlaris"],
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color=ACCENT_GREEN,
                                ),
                            ],
                        ),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text("Rata-rata Order", size=12, color=TEXT_SECONDARY),
                                ft.Text(
                                    f"Rp {data['rata_rata_order']:,}",
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color=ACCENT_GOLD,
                                ),
                            ],
                        ),
                        ft.Divider(height=1, color=BORDER_COLOR),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text("Pesanan Pembeli", size=12, color=TEXT_SECONDARY),
                                ft.Text(
                                    f"{data['order_pembeli']['jumlah']}x • Rp {data['order_pembeli']['total']:,}",
                                    size=12,
                                    weight=ft.FontWeight.W_600,
                                    color=TEXT_PRIMARY,
                                ),
                            ],
                        ),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text("Kasir Penjual", size=12, color=TEXT_SECONDARY),
                                ft.Text(
                                    f"{data['order_penjual']['jumlah']}x • Rp {data['order_penjual']['total']:,}",
                                    size=12,
                                    weight=ft.FontWeight.W_600,
                                    color=TEXT_PRIMARY,
                                ),
                            ],
                        ),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text("Tunai / QRIS", size=12, color=TEXT_SECONDARY),
                                ft.Text(
                                    f"{data['pembayaran_tunai']['jumlah']}x Tunai • {data['pembayaran_qris']['jumlah']}x QRIS",
                                    size=12,
                                    weight=ft.FontWeight.W_600,
                                    color=TEXT_PRIMARY,
                                ),
                            ],
                        ),
                    ],
                ),
            ),
            ft.Container(
                bgcolor=PRIMARY_HOVER,
                border_radius=12,
                padding=ft.Padding.symmetric(vertical=10, horizontal=12),
                ink=True,
                on_click=klik_export,
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Icon(ft.Icons.DOWNLOAD, color=BG_CARD, size=18),
                        ft.Text("Export Laporan Penjualan (.csv)", size=13, weight=ft.FontWeight.BOLD, color=BG_CARD),
                    ],
                ),
            ),
            notif,
        ]

    def klik_export(e):
        try:
            hasil = on_export_excel() if on_export_excel else export_laporan_penjualan()
            notif.value = f"Laporan disimpan di: {hasil}"
            notif.color = ACCENT_GREEN
        except Exception as err:
            notif.value = f"Gagal mengekspor laporan: {err}"
            notif.color = PRIMARY
        notif.update()

    def klik_refresh(e):
        notif.value = ""
        muat_data()
        wadah_konten.update()

    muat_data()

    return ft.Column(
        expand=True,
        spacing=0,
        controls=[
            buat_header_halaman(
                "Keuangan & Analisis",
                on_back,
                aksi=ft.IconButton(
                    ft.Icons.REFRESH,
                    icon_color=TEXT_PRIMARY,
                    tooltip="Perbarui Data",
                    on_click=klik_refresh,
                ),
            ),
            ft.Container(
                expand=True,
                padding=12,
                content=wadah_konten,
            ),
        ],
    )
