import flet as ft

from pages.user.beranda_user import WARNA_BG, WARNA_CARD, WARNA_BORDER, WARNA_PRIMARY, WARNA_TEXT_DARK, WARNA_TEXT_MUTED


STATUS_PESANAN = ["Masuk", "Diproses", "Pesanan Selesai"]


def format_rupiah(angka):
    return f"Rp {int(angka):,}".replace(",", ".")


def buat_halaman_status_order(daftar_pesanan, on_kembali=None):
    """Menampilkan daftar pesanan dan perkembangan statusnya untuk pembeli."""
    root = ft.Container(expand=True, bgcolor=WARNA_BG, padding=14)
    daftar_kartu = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)

    def render():
        daftar_kartu.controls.clear()

        if not daftar_pesanan:
            daftar_kartu.controls.append(
                ft.Container(
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=8,
                        controls=[
                            ft.Icon(ft.Icons.RECEIPT_LONG_OUTLINED, size=42, color=WARNA_TEXT_MUTED),
                            ft.Text("Belum ada pesanan", size=18, weight=ft.FontWeight.BOLD, color=WARNA_TEXT_DARK),
                            ft.Text("Pesanan yang kamu buat akan muncul di sini.", size=13, color=WARNA_TEXT_MUTED, text_align=ft.TextAlign.CENTER),
                            ft.Button("Mulai Belanja", on_click=lambda e: on_kembali() if on_kembali else None),
                        ],
                    ),
                )
            )
            return

        # Pesanan terbaru ditampilkan lebih dulu.
        for order in reversed(daftar_pesanan):
            status = order.get("status", "Masuk")
            tahap = STATUS_PESANAN.index(status) if status in STATUS_PESANAN else 0
            warna_status = ["#B45309", WARNA_PRIMARY, "#2E7D32"][tahap]
            latar_status = ["#FEF3C7", "#FAECE6", "#DCFCE7"][tahap]

            langkah = ft.Row(
                spacing=0,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        expand=True,
                        content=ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=5,
                            controls=[
                                ft.Container(width=14, height=14, border_radius=7, bgcolor=warna_status if i <= tahap else "#E7E5E4"),
                                ft.Text(label, size=9, color=warna_status if i <= tahap else WARNA_TEXT_MUTED, text_align=ft.TextAlign.CENTER),
                            ],
                        ),
                    )
                    for i, label in enumerate(["Diterima", "Diproses", "Selesai"])
                ],
            )

            daftar_kartu.controls.append(
                ft.Container(
                    bgcolor=WARNA_CARD,
                    border=ft.Border.all(1, WARNA_BORDER),
                    border_radius=14,
                    padding=14,
                    content=ft.Column(
                        spacing=12,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(order.get("kode", "Pesanan"), size=13, weight=ft.FontWeight.BOLD, color=WARNA_TEXT_DARK),
                                    ft.Container(
                                        bgcolor=latar_status,
                                        border_radius=8,
                                        padding=ft.Padding.symmetric(horizontal=9, vertical=5),
                                        content=ft.Text(status, size=11, weight=ft.FontWeight.BOLD, color=warna_status),
                                    ),
                                ],
                            ),
                            ft.Text(order.get("restoran", "Warung Padang Sederhana"), size=13, weight=ft.FontWeight.W_600, color=WARNA_TEXT_DARK),
                            ft.Text(order.get("item", "Rincian pesanan tidak tersedia"), size=12, color=WARNA_TEXT_MUTED),
                            langkah,
                            ft.Divider(height=1, color=WARNA_BORDER),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text("Total pembayaran", size=12, color=WARNA_TEXT_MUTED),
                                    ft.Text(format_rupiah(order.get("total", 0)), size=14, weight=ft.FontWeight.BOLD, color=WARNA_PRIMARY),
                                ],
                            ),
                        ],
                    ),
                )
            )

    render()
    root.content = ft.Column(
        expand=True,
        spacing=14,
        controls=[
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.TextButton("← Kembali", on_click=lambda e: on_kembali() if on_kembali else None),
                    ft.Text("Status Pesanan", size=20, weight=ft.FontWeight.BOLD, color=WARNA_TEXT_DARK),
                    ft.Container(width=75),
                ],
            ),
            daftar_kartu,
        ],
    )
    return root
