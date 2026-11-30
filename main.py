import flet as ft
from pages.auth.login import buat_halaman_login
from pages.user.beranda_user import RESTORAN_AKTIF, buat_beranda_user
from pages.user.keranjang_pembeli import tampilkan_keranjang
from pages.penjual.beranda_penjual import buat_beranda_penjual
from pages.user.pembayaran import tampilkan_pembayaran
from pages.user.status_order import buat_halaman_status_order

def main(page: ft.Page):
    page.title = "Padang"
    page.window.width = 400
    page.window.height = 800
    page.bgcolor = "#faf6f0"
    daftar_pesanan = []

    def keluar_akun(e):
        tampilkan_login()

    def selesai_pembayaran(data_pembayaran):
        metode = data_pembayaran["metode"]

        nomor_pesanan = len(daftar_pesanan) + 1
        ringkasan_item = ", ".join(
            f"{item['jumlah']}x {item['nama']}"
            for item in data_pembayaran["items"]
        )
        daftar_pesanan.append({
            "kode": f"ORD-{nomor_pesanan:04d}",
            "status": "Masuk",
            "restoran": RESTORAN_AKTIF["nama"],
            "item": ringkasan_item,
            "total": data_pembayaran["total"],
        })

        if metode == "Tunai":
            pesan = (
                "Pembayaran tunai berhasil dicatat! "
                f"Kembalian: Rp "
                f"{data_pembayaran['kembalian']:,}"
            )
        else:
            pesan = (
                "Pesanan QRIS dicatat. "
                "Menunggu verifikasi pembayaran."
            )

        page.clean()

        page.snack_bar = ft.SnackBar(
            content=ft.Text(pesan),
            bgcolor="#15803D" if metode == "Tunai" else "#D95D39"
        )
        page.snack_bar.open = True

        # Tampilkan status pesanan yang baru saja dibayar.
        buka_status_pesanan()

    def tampilkan_beranda_user(keranjang=None):
        page.clean()
        page.add(
            buat_beranda_user(
                on_checkout=buka_keranjang,
                keranjang_awal=keranjang,
            )
        )

    def buka_status_pesanan(e=None):
        page.clean()
        page.add(
            buat_halaman_status_order(
                daftar_pesanan,
                on_kembali=tampilkan_beranda_user,
            )
        )

    def buka_keranjang(keranjang: dict[str, int]):
        page.clean()
        page.add(
            tampilkan_keranjang(
                keranjang,
                RESTORAN_AKTIF["menu"],
                on_kembali=lambda: tampilkan_beranda_user(keranjang),
                on_checkout=lanjut_checkout,
            )
        )

    def lanjut_checkout(keranjang: dict[str, int]):
        page.clean()
        page.add(
            tampilkan_pembayaran(
                keranjang,
                RESTORAN_AKTIF["menu"],
                on_kembali=lambda: buka_keranjang(keranjang),
                on_selesai=selesai_pembayaran,
            )
        )

    def buka_beranda_role(role: str, nama_user: str):
        page.clean()

        if role == "user":
            page.appbar = ft.AppBar(
                title=ft.Text(f"Halo, {nama_user}", color="black"),
                bgcolor="#faf6f0",
                actions=[
                    ft.IconButton(
                        ft.Icons.RECEIPT_LONG_OUTLINED,
                        icon_color="black",
                        tooltip="Status Pesanan",
                        on_click=buka_status_pesanan,
                    ),
                    ft.IconButton(
                        ft.Icons.LOGOUT,
                        icon_color="black",
                        tooltip="Logout",
                        on_click=keluar_akun,
                    )
                ],
            )
            tampilkan_beranda_user()
            return
        else:
            page.appbar = ft.AppBar(
                title=ft.Text(f"Toko: {nama_user}", color="black"),
                    bgcolor="#faf6f0",
                        actions=[
                            ft.IconButton(
                        ft.Icons.LOGOUT,
                        icon_color="black",
                        tooltip="Logout",
                        on_click=keluar_akun,
                    )
                ],
            )
            konten = buat_beranda_penjual()
            page.add(konten)
            return
        
    def tampilkan_login():
        page.clean()
        page.appbar = None
        page.add(buat_halaman_login(on_login_success=buka_beranda_role))

    # Mulai dari halaman login
    tampilkan_login()


if __name__ == "__main__":
    ft.run(main, assets_dir="assets", view=ft.AppView.FLET_APP)
