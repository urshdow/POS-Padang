import flet as ft

from . import (
    ACCENT_GREEN,
    BG_CARD,
    BG_SECONDARY,
    BORDER_COLOR,
    PRIMARY,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    buat_header_halaman,
    buat_kotak_gambar,
    buat_tag,
    warna_status_pesanan,
)
from services.database import ambil_pesanan, ubah_status_pesanan


TAB_KONDISI = [
    {"status": "Masuk", "label": "Masuk"},
    {"status": "Diproses", "label": "Diproses"},
    {"status": "Pesanan Selesai", "label": "Selesai"},
]

FILTER_SUMBER = [
    {"value": None, "label": "Semua"},
    {"value": "pembeli", "label": "Pembeli"},
    {"value": "penjual", "label": "Kasir Penjual"},
]


def buat_halaman_pesanan(on_back=None):
    tab_aktif = {"status": "Masuk", "sumber": None}
    baris_tab = ft.Row(spacing=0)
    baris_sumber = ft.Row(spacing=6)
    daftar_kartu = ft.Column(spacing=10)

    def pindah_tab(status_baru):
        tab_aktif["status"] = status_baru
        render_tabs()
        render_pesanan()
        baris_tab.update()
        daftar_kartu.update()

    def pindah_sumber(sumber_baru):
        tab_aktif["sumber"] = sumber_baru
        render_sumber()
        render_tabs()
        render_pesanan()
        baris_sumber.update()
        baris_tab.update()
        daftar_kartu.update()

    def render_tabs():
        baris_tab.controls.clear()
        for t in TAB_KONDISI:
            aktif = tab_aktif["status"] == t["status"]
            jumlah = len(ambil_pesanan(status=t["status"], sumber=tab_aktif["sumber"]))

            baris_tab.controls.append(
                ft.Container(
                    expand=True,
                    ink=True,
                    padding=ft.Padding.only(top=10, left=4, right=4),
                    on_click=lambda _, s=t["status"]: pindah_tab(s),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                        spacing=8,
                        controls=[
                            ft.Text(
                                f"{t['label']} ({jumlah})",
                                size=12,
                                weight=ft.FontWeight.BOLD if aktif else ft.FontWeight.W_500,
                                color=PRIMARY if aktif else TEXT_SECONDARY,
                                text_align=ft.TextAlign.CENTER,
                                max_lines=1,
                            ),
                            ft.Container(
                                height=3,
                                bgcolor=PRIMARY if aktif else "transparent",
                                border_radius=2,
                            ),
                        ],
                    ),
                )
            )

    def render_sumber():
        baris_sumber.controls = [
            ft.Container(
                bgcolor=PRIMARY if tab_aktif["sumber"] == f["value"] else BG_CARD,
                border=ft.Border.all(
                    1, PRIMARY if tab_aktif["sumber"] == f["value"] else BORDER_COLOR
                ),
                border_radius=10,
                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                ink=True,
                on_click=lambda _, v=f["value"]: pindah_sumber(v),
                content=ft.Text(
                    f["label"],
                    size=11,
                    weight=ft.FontWeight.W_600,
                    color=BG_CARD if tab_aktif["sumber"] == f["value"] else TEXT_SECONDARY,
                ),
            )
            for f in FILTER_SUMBER
        ]

    wadah_tab = ft.Container(
        bgcolor=BG_CARD,
        border=ft.Border.only(bottom=ft.BorderSide(1, BORDER_COLOR)),
        content=baris_tab,
    )

    def render_pesanan():
        daftar_kartu.controls.clear()
        pesanan_terfilter = ambil_pesanan(
            status=tab_aktif["status"],
            sumber=tab_aktif["sumber"],
        )

        if not pesanan_terfilter:
            daftar_kartu.controls.append(
                ft.Container(
                    bgcolor=BG_CARD,
                    border_radius=14,
                    border=ft.Border.all(1, BORDER_COLOR),
                    padding=ft.Padding.symmetric(vertical=32, horizontal=16),
                    alignment=ft.Alignment(0, 0),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=6,
                        controls=[
                            ft.Icon(ft.Icons.RECEIPT_LONG_OUTLINED, size=36, color=TEXT_SECONDARY),
                            ft.Text(
                                f"Belum ada pesanan berstatus {tab_aktif['status']}",
                                size=12,
                                color=TEXT_SECONDARY,
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ],
                    ),
                )
            )
            return

        for order in pesanan_terfilter:
            status = order["status"]
            bg_st, fg_st = warna_status_pesanan(status)
            is_kasir = order.get("sumber") == "penjual"

            def lanjut_tahap(e, o=order):
                if o["status"] == "Masuk":
                    status_baru = "Diproses"
                elif o["status"] == "Diproses":
                    status_baru = "Pesanan Selesai"
                else:
                    return
                ubah_status_pesanan(o["id"], status_baru)
                render_tabs()
                render_pesanan()
                baris_tab.update()
                daftar_kartu.update()

            if status == "Masuk":
                tombol_aksi = ft.Button(
                    "Proses Pesanan",
                    bgcolor=PRIMARY,
                    color=BG_CARD,
                    on_click=lanjut_tahap,
                )
            elif status == "Diproses":
                tombol_aksi = ft.Button(
                    "Selesaikan",
                    bgcolor=ACCENT_GREEN,
                    color=BG_CARD,
                    on_click=lanjut_tahap,
                )
            else:
                tombol_aksi = buat_tag("Selesai ✓", "#DCFCE7", ACCENT_GREEN)

            daftar_kartu.controls.append(
                ft.Container(
                    bgcolor=BG_CARD,
                    border_radius=14,
                    border=ft.Border.all(1, BORDER_COLOR),
                    padding=12,
                    content=ft.Column(
                        spacing=10,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Row(
                                        spacing=5,
                                        controls=[
                                            buat_tag(order["kode"]),
                                            buat_tag(
                                                "Kasir" if is_kasir else "Pembeli",
                                                "#DBEAFE" if is_kasir else BG_SECONDARY,
                                                "#1D4ED8" if is_kasir else TEXT_SECONDARY,
                                            ),
                                        ],
                                    ),
                                    buat_tag(status, bg_st, fg_st),
                                ],
                            ),
                            ft.Row(
                                vertical_alignment=ft.CrossAxisAlignment.START,
                                spacing=10,
                                controls=[
                                    buat_kotak_gambar(order["gambar"], ft.Icons.SOUP_KITCHEN_OUTLINED),
                                    ft.Column(
                                        expand=True,
                                        spacing=3,
                                        controls=[
                                            ft.Text(
                                                order["pembeli"],
                                                size=14,
                                                weight=ft.FontWeight.BOLD,
                                                color=TEXT_PRIMARY,
                                            ),
                                            ft.Text(order["item"], size=12, color=TEXT_SECONDARY),
                                            ft.Text(
                                                f"{order.get('metode', 'Tunai')} • {order.get('status_bayar', 'Dibayar')}",
                                                size=10,
                                                color=TEXT_SECONDARY,
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Divider(height=1, color=BORDER_COLOR),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Column(
                                        spacing=0,
                                        controls=[
                                            ft.Text("Total Pembayaran", size=10, color=TEXT_SECONDARY),
                                            ft.Text(
                                                f"Rp {order['total']:,}",
                                                size=14,
                                                weight=ft.FontWeight.BOLD,
                                                color=TEXT_PRIMARY,
                                            ),
                                        ],
                                    ),
                                    tombol_aksi,
                                ],
                            ),
                        ],
                    ),
                )
            )

    def refresh(e):
        render_tabs()
        render_pesanan()
        baris_tab.update()
        daftar_kartu.update()

    render_sumber()
    render_tabs()
    render_pesanan()

    return ft.Column(
        expand=True,
        spacing=0,
        controls=[
            buat_header_halaman(
                "Daftar Pesanan",
                on_back,
                aksi=ft.IconButton(
                    ft.Icons.REFRESH,
                    icon_color=TEXT_PRIMARY,
                    tooltip="Perbarui Pesanan",
                    on_click=refresh,
                ),
            ),
            wadah_tab,
            ft.Container(
                padding=ft.Padding.only(left=12, right=12, top=10, bottom=0),
                content=baris_sumber,
            ),
            ft.Container(
                expand=True,
                padding=12,
                content=ft.Column(
                    expand=True,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=10,
                    controls=[daftar_kartu],
                ),
            ),
        ],
    )
