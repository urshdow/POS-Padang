import flet as ft

from services.database import daftar_pembeli, login_pengguna


WARNA_BG = "#FAF6F0"
WARNA_CARD = "#FFFFFF"
WARNA_BORDER = "#E5E0D8"
WARNA_PRIMARY = "#D95D39"
WARNA_TEXT = "#2D241E"
WARNA_MUTED = "#786B61"
WARNA_ERROR = "#DC2626"


def buat_halaman_login(on_login_success):
    """Halaman masuk dan pendaftaran akun pembeli yang terhubung ke SQLite."""
    mode = {"value": "masuk"}  # "masuk" | "daftar"

    # Field mode Masuk (tanpa dropdown role; role ditentukan dari database)
    input_user = ft.TextField(
        label="Email atau No. HP",
        hint_text="Contoh: budi@email.com atau 08123456789",
        width=320,
        color=WARNA_TEXT,
        bgcolor=WARNA_CARD,
        border_color=WARNA_BORDER,
        focused_border_color=WARNA_PRIMARY,
        border_radius=12,
    )
    input_pass = ft.TextField(
        label="Kata Sandi",
        password=True,
        can_reveal_password=True,
        width=320,
        color=WARNA_TEXT,
        bgcolor=WARNA_CARD,
        border_color=WARNA_BORDER,
        focused_border_color=WARNA_PRIMARY,
        border_radius=12,
    )

    # Field mode Buat Akun Pembeli
    input_nama = ft.TextField(
        label="Nama Lengkap",
        hint_text="Contoh: Budi Santoso",
        width=320,
        color=WARNA_TEXT,
        bgcolor=WARNA_CARD,
        border_color=WARNA_BORDER,
        focused_border_color=WARNA_PRIMARY,
        border_radius=12,
    )
    input_daftar_id = ft.TextField(
        label="Email atau No. HP",
        hint_text="Digunakan untuk masuk ke akun",
        width=320,
        color=WARNA_TEXT,
        bgcolor=WARNA_CARD,
        border_color=WARNA_BORDER,
        focused_border_color=WARNA_PRIMARY,
        border_radius=12,
    )
    input_alamat = ft.TextField(
        label="Alamat Pengantaran (Opsional)",
        hint_text="Contoh: Jl. Soekarno Hatta No. 10",
        width=320,
        color=WARNA_TEXT,
        bgcolor=WARNA_CARD,
        border_color=WARNA_BORDER,
        focused_border_color=WARNA_PRIMARY,
        border_radius=12,
    )
    input_daftar_pass = ft.TextField(
        label="Kata Sandi (min. 4 karakter)",
        password=True,
        can_reveal_password=True,
        width=320,
        color=WARNA_TEXT,
        bgcolor=WARNA_CARD,
        border_color=WARNA_BORDER,
        focused_border_color=WARNA_PRIMARY,
        border_radius=12,
    )
    input_daftar_konfirm = ft.TextField(
        label="Konfirmasi Kata Sandi",
        password=True,
        can_reveal_password=True,
        width=320,
        color=WARNA_TEXT,
        bgcolor=WARNA_CARD,
        border_color=WARNA_BORDER,
        focused_border_color=WARNA_PRIMARY,
        border_radius=12,
    )

    pesan_error = ft.Text("", color=WARNA_ERROR, size=12, text_align=ft.TextAlign.CENTER)
    wadah_form = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12)

    def tampilkan_error(teks):
        pesan_error.value = teks
        pesan_error.update()

    def ganti_mode(mode_baru):
        mode["value"] = mode_baru
        pesan_error.value = ""
        render_form()
        wadah_form.update()

    def klik_masuk(e):
        try:
            user = login_pengguna(
                identifier=input_user.value,
                password=input_pass.value,
            )
        except ValueError as err:
            tampilkan_error(str(err))
            return

        on_login_success(user=user, is_new=False)

    def klik_daftar(e):
        sandi = input_daftar_pass.value or ""
        konfirm = input_daftar_konfirm.value or ""
        if sandi != konfirm:
            tampilkan_error("Konfirmasi kata sandi tidak cocok.")
            return

        try:
            user = daftar_pembeli(
                nama=input_nama.value,
                identifier=input_daftar_id.value,
                password=sandi,
                alamat=input_alamat.value or "",
            )
        except ValueError as err:
            tampilkan_error(str(err))
            return

        on_login_success(user=user, is_new=True)

    input_pass.on_submit = klik_masuk
    input_daftar_konfirm.on_submit = klik_daftar

    def buat_tab_mode():
        masuk_aktif = mode["value"] == "masuk"
        return ft.Container(
            width=320,
            bgcolor="#EFE7DC",
            border_radius=12,
            padding=4,
            content=ft.Row(
                spacing=4,
                controls=[
                    ft.Container(
                        expand=True,
                        bgcolor=WARNA_CARD if masuk_aktif else "transparent",
                        border_radius=10,
                        padding=ft.Padding.symmetric(vertical=9),
                        alignment=ft.Alignment.CENTER,
                        ink=True,
                        on_click=lambda _: ganti_mode("masuk"),
                        content=ft.Text(
                            "Masuk",
                            size=13,
                            weight=ft.FontWeight.BOLD if masuk_aktif else ft.FontWeight.W_500,
                            color=WARNA_PRIMARY if masuk_aktif else WARNA_MUTED,
                        ),
                    ),
                    ft.Container(
                        expand=True,
                        bgcolor=WARNA_CARD if not masuk_aktif else "transparent",
                        border_radius=10,
                        padding=ft.Padding.symmetric(vertical=9),
                        alignment=ft.Alignment.CENTER,
                        ink=True,
                        on_click=lambda _: ganti_mode("daftar"),
                        content=ft.Text(
                            "Buat Akun",
                            size=13,
                            weight=ft.FontWeight.BOLD if not masuk_aktif else ft.FontWeight.W_500,
                            color=WARNA_PRIMARY if not masuk_aktif else WARNA_MUTED,
                        ),
                    ),
                ],
            ),
        )

    def render_form():
        wadah_form.controls.clear()

        subtitle = (
            "Masuk dengan akun Anda"
            if mode["value"] == "masuk"
            else "Daftar akun pembeli baru"
        )

        wadah_form.controls.extend(
            [
                ft.Container(
                    width=64,
                    height=64,
                    content=ft.Image(src="Desain Tanpa Judul (1).png"),
                ),
                ft.Text("Padang", size=28, weight=ft.FontWeight.BOLD, color=WARNA_TEXT),
                ft.Text(subtitle, size=13, color=WARNA_MUTED),
                ft.Container(height=4),
                buat_tab_mode(),
                ft.Container(height=2),
            ]
        )

        if mode["value"] == "masuk":
            wadah_form.controls.extend(
                [
                    input_user,
                    input_pass,
                    pesan_error,
                    ft.Button(
                        "Masuk",
                        width=320,
                        height=45,
                        on_click=klik_masuk,
                        color=WARNA_BG,
                        bgcolor=WARNA_PRIMARY,
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=4,
                        controls=[
                            ft.Text("Belum punya akun pembeli?", size=12, color=WARNA_MUTED),
                            ft.GestureDetector(
                                on_tap=lambda _: ganti_mode("daftar"),
                                content=ft.Text(
                                    "Buat Akun",
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color=WARNA_PRIMARY,
                                ),
                            ),
                        ],
                    ),
                ]
            )
        else:
            wadah_form.controls.extend(
                [
                    input_nama,
                    input_daftar_id,
                    input_alamat,
                    input_daftar_pass,
                    input_daftar_konfirm,
                    pesan_error,
                    ft.Button(
                        "Buat Akun & Masuk",
                        width=320,
                        height=45,
                        on_click=klik_daftar,
                        color=WARNA_BG,
                        bgcolor=WARNA_PRIMARY,
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=4,
                        controls=[
                            ft.Text("Sudah punya akun?", size=12, color=WARNA_MUTED),
                            ft.GestureDetector(
                                on_tap=lambda _: ganti_mode("masuk"),
                                content=ft.Text(
                                    "Masuk di sini",
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color=WARNA_PRIMARY,
                                ),
                            ),
                        ],
                    ),
                ]
            )

    render_form()

    return ft.Container(
        expand=True,
        bgcolor=WARNA_BG,
        padding=ft.Padding.symmetric(horizontal=16, vertical=20),
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[wadah_form],
        ),
    )
