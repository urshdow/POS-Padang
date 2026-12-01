import flet as ft

from pages.auth.login import buat_halaman_login
from pages.penjual.beranda_penjual import buat_beranda_penjual
from pages.user.beranda_user import RESTORAN_AKTIF, buat_beranda_user
from pages.user.keranjang_pembeli import tampilkan_keranjang
from pages.user.pembayaran import tampilkan_pembayaran
from pages.user.status_order import buat_halaman_status_order
from services.database import (
    ambil_menu,
    ambil_pesanan,
    buat_pesanan,
    init_database,
)
from services.export_excel import export_laporan_penjualan


def main(page: ft.Page):
    init_database(RESTORAN_AKTIF["menu"])
    RESTORAN_AKTIF["menu"] = ambil_menu()

    page.title = "Padang"
    page.window.width = 400
    page.window.height = 800
    page.bgcolor = "#faf6f0"
    sesi = {"user_id": None, "nama": "", "identifier": "", "role": None}

    def tampilkan_pesan(teks, bgcolor="#15803D"):
        page.show_dialog(ft.SnackBar(content=ft.Text(teks), bgcolor=bgcolor))

    def keluar_akun(e):
        sesi.update({"user_id": None, "nama": "", "identifier": "", "role": None})
        tampilkan_login()

    def selesai_pembayaran(data_pembayaran):
        metode = data_pembayaran["metode"]
        kode = buat_pesanan(
            sesi["user_id"],
            data_pembayaran,
            RESTORAN_AKTIF["nama"],
            sumber="pembeli",
            nama_pelanggan=sesi["nama"],
        )
        RESTORAN_AKTIF["menu"] = ambil_menu()

        if metode == "Tunai":
            pesan = (
                f"Pesanan {kode} dicatat! "
                f"Kembalian: Rp {data_pembayaran['kembalian']:,}"
            )
        else:
            pesan = f"Pesanan {kode} (QRIS) dicatat. Menunggu verifikasi."

        tampilkan_pesan(pesan, bgcolor="#15803D" if metode == "Tunai" else "#D95D39")
        buka_status_pesanan()

    def tampilkan_beranda_user(keranjang=None):
        RESTORAN_AKTIF["menu"] = ambil_menu()
        page.clean()
        page.add(
            buat_beranda_user(
                on_checkout=buka_keranjang,
                keranjang_awal=keranjang,
            )
        )

    def muat_pesanan_pembeli():
        if not sesi["user_id"]:
            return []
        return ambil_pesanan(user_id=sesi["user_id"], sumber="pembeli")

    def buka_status_pesanan(e=None):
        page.clean()
        page.add(
            buat_halaman_status_order(
                muat_pesanan_pembeli(),
                on_kembali=tampilkan_beranda_user,
                muat_ulang=muat_pesanan_pembeli,
            )
        )

    def buka_keranjang(keranjang: dict[str, int]):
        RESTORAN_AKTIF["menu"] = ambil_menu()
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
        RESTORAN_AKTIF["menu"] = ambil_menu()
        page.clean()
        page.add(
            tampilkan_pembayaran(
                keranjang,
                RESTORAN_AKTIF["menu"],
                on_kembali=lambda: buka_keranjang(keranjang),
                on_selesai=selesai_pembayaran,
            )
        )

    def buka_beranda_role(user: dict, is_new: bool = False):
        page.clean()
        sesi["user_id"] = user["id"]
        sesi["nama"] = user["nama"]
        sesi["identifier"] = user["identifier"]
        sesi["role"] = user["role"]

        if is_new:
            tampilkan_pesan(f"Akun berhasil dibuat! Selamat datang, {user['nama']}.")

        if user["role"] == "user":
            page.appbar = ft.AppBar(
                title=ft.Text(f"Halo, {user['nama']}", color="black"),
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
                    ),
                ],
            )
            tampilkan_beranda_user()
            return

        page.appbar = ft.AppBar(
            title=ft.Text(f"Toko: {user['nama']}", color="black"),
            bgcolor="#faf6f0",
            actions=[
                ft.IconButton(
                    ft.Icons.LOGOUT,
                    icon_color="black",
                    tooltip="Logout",
                    on_click=keluar_akun,
                ),
            ],
        )
        page.add(
            buat_beranda_penjual(
                penjual_id=user["id"],
                nama_toko=user["nama"],
                on_export_excel=export_laporan_penjualan,
            )
        )

    def tampilkan_login():
        page.clean()
        page.appbar = None
        page.add(buat_halaman_login(on_login_success=buka_beranda_role))

    tampilkan_login()


if __name__ == "__main__":
    ft.run(main, assets_dir="assets", view=ft.AppView.FLET_APP)
