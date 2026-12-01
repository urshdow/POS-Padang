from pathlib import Path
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
)
from services.database import (
    ROOT_DIR,
    ambil_menu,
    hapus_menu,
    tambah_menu,
    ubah_menu,
    ubah_stok_menu,
)


KATEGORI_MENU = ["Daging", "Ayam", "Ikan", "Telur", "Pelengkap", "Minuman"]


def _daftar_gambar_menu():
    folder = ROOT_DIR / "assets" / "Menu"
    if not folder.exists():
        return []
    return sorted(f"Menu/{p.name}" for p in folder.iterdir() if p.is_file())


def buat_halaman_menu(on_back=None):
    wadah_kartu = ft.Column(spacing=10)

    def buka_dialog_menu(e, menu=None):
        page = e.page
        is_edit = menu is not None

        in_nama = ft.TextField(
            label="Nama Menu",
            value=menu["nama"] if is_edit else "",
            border_radius=10,
        )
        in_kategori = ft.Dropdown(
            label="Kategori",
            value=menu["kategori"] if is_edit and menu["kategori"] in KATEGORI_MENU else KATEGORI_MENU[0],
            options=[ft.dropdown.Option(k, k) for k in KATEGORI_MENU],
            border_radius=10,
        )
        in_harga = ft.TextField(
            label="Harga (Rp)",
            value=str(menu["harga"]) if is_edit else "",
            keyboard_type=ft.KeyboardType.NUMBER,
            border_radius=10,
        )
        in_stok = ft.TextField(
            label="Stok",
            value=str(menu["stok"]) if is_edit else "25",
            keyboard_type=ft.KeyboardType.NUMBER,
            border_radius=10,
        )
        opsi_gambar = [ft.dropdown.Option("", "Tanpa Gambar")] + [
            ft.dropdown.Option(g, g.replace("Menu/", "")) for g in _daftar_gambar_menu()
        ]
        in_gambar = ft.Dropdown(
            label="Gambar Menu",
            value=menu["gambar"] if is_edit else "",
            options=opsi_gambar,
            border_radius=10,
        )
        err_text = ft.Text("", size=11, color=PRIMARY)

        def simpan(ev):
            try:
                harga = int((in_harga.value or "").strip())
                stok = int((in_stok.value or "0").strip())
                if is_edit:
                    ubah_menu(
                        menu["id"],
                        in_nama.value,
                        in_kategori.value,
                        harga,
                        stok,
                        in_gambar.value or "",
                    )
                else:
                    tambah_menu(
                        in_nama.value,
                        in_kategori.value,
                        harga,
                        stok,
                        in_gambar.value or "",
                    )
            except ValueError as err:
                err_text.value = str(err) if "invalid literal" not in str(err) else "Harga dan stok harus berupa angka."
                err_text.update()
                return

            page.pop_dialog()
            render_menu()
            wadah_kartu.update()

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Edit Menu" if is_edit else "Tambah Menu Baru", size=16, weight=ft.FontWeight.BOLD),
            content=ft.Column(
                tight=True,
                spacing=10,
                width=300,
                controls=[in_nama, in_kategori, in_harga, in_stok, in_gambar, err_text],
            ),
            actions=[
                ft.TextButton("Batal", on_click=lambda ev: page.pop_dialog()),
                ft.Button("Simpan", bgcolor=PRIMARY, color=BG_CARD, on_click=simpan),
            ],
        )
        page.show_dialog(dlg)

    def konfirmasi_hapus(e, menu):
        page = e.page

        def ya_hapus(ev):
            hapus_menu(menu["id"])
            page.pop_dialog()
            render_menu()
            wadah_kartu.update()

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Hapus Menu?", size=16, weight=ft.FontWeight.BOLD),
            content=ft.Text(f"Menu '{menu['nama']}' akan dinonaktifkan dari daftar menu."),
            actions=[
                ft.TextButton("Batal", on_click=lambda ev: page.pop_dialog()),
                ft.Button("Hapus", bgcolor=PRIMARY, color=BG_CARD, on_click=ya_hapus),
            ],
        )
        page.show_dialog(dlg)

    def render_menu():
        wadah_kartu.controls.clear()
        daftar = ambil_menu()

        for m in daftar:
            lbl_stok = ft.Text(
                f"Stok: {m['stok']}",
                size=12,
                weight=ft.FontWeight.BOLD,
                color=ACCENT_GREEN if m["stok"] > 0 else PRIMARY,
            )

            def edit_stok(e, menu=m, delta=1, lbl=lbl_stok):
                menu["stok"] = max(0, menu["stok"] + delta)
                ubah_stok_menu(menu["id"], menu["stok"])
                lbl.value = f"Stok: {menu['stok']}"
                lbl.color = ACCENT_GREEN if menu["stok"] > 0 else PRIMARY
                lbl.update()

            wadah_kartu.controls.append(
                ft.Container(
                    bgcolor=BG_CARD,
                    border_radius=14,
                    border=ft.Border.all(1, BORDER_COLOR),
                    padding=12,
                    content=ft.Column(
                        spacing=10,
                        controls=[
                            ft.Row(
                                vertical_alignment=ft.CrossAxisAlignment.START,
                                spacing=10,
                                controls=[
                                    buat_kotak_gambar(m["gambar"]),
                                    ft.Column(
                                        expand=True,
                                        spacing=4,
                                        controls=[
                                            ft.Row(
                                                wrap=True,
                                                spacing=5,
                                                controls=[
                                                    buat_tag(m["kategori"], BG_SECONDARY, TEXT_SECONDARY),
                                                    buat_tag(m["id"], "#F3E5E5", "#800000"),
                                                ],
                                            ),
                                            ft.Text(m["nama"], size=14, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                                        ],
                                    ),
                                    ft.Row(
                                        spacing=0,
                                        controls=[
                                            ft.IconButton(
                                                ft.Icons.EDIT_OUTLINED,
                                                icon_size=18,
                                                icon_color=TEXT_SECONDARY,
                                                tooltip="Edit Menu",
                                                on_click=lambda e, menu=m: buka_dialog_menu(e, menu),
                                            ),
                                            ft.IconButton(
                                                ft.Icons.DELETE_OUTLINE,
                                                icon_size=18,
                                                icon_color=PRIMARY,
                                                tooltip="Hapus Menu",
                                                on_click=lambda e, menu=m: konfirmasi_hapus(e, menu),
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Divider(height=1, color=BORDER_COLOR),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Column(
                                        spacing=0,
                                        controls=[
                                            ft.Text("Harga", size=10, color=TEXT_SECONDARY),
                                            ft.Text(f"Rp {m['harga']:,}", size=14, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                                        ],
                                    ),
                                    ft.Row(
                                        spacing=0,
                                        controls=[
                                            ft.IconButton(
                                                ft.Icons.REMOVE_CIRCLE_OUTLINE,
                                                icon_color=PRIMARY,
                                                on_click=lambda e, menu=m, lbl=lbl_stok: edit_stok(e, menu, -1, lbl),
                                            ),
                                            lbl_stok,
                                            ft.IconButton(
                                                ft.Icons.ADD_CIRCLE_OUTLINE,
                                                icon_color=ACCENT_GREEN,
                                                on_click=lambda e, menu=m, lbl=lbl_stok: edit_stok(e, menu, 1, lbl),
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            )

    render_menu()

    return ft.Column(
        expand=True,
        spacing=0,
        controls=[
            buat_header_halaman(
                "Kelola Menu & Stok",
                on_back,
                aksi=ft.IconButton(
                    ft.Icons.ADD_CIRCLE,
                    icon_color=PRIMARY,
                    tooltip="Tambah Menu Baru",
                    on_click=lambda e: buka_dialog_menu(e, None),
                ),
            ),
            ft.Container(
                expand=True,
                padding=12,
                content=ft.Column(
                    expand=True,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=10,
                    controls=[
                        ft.Button(
                            "+ Tambah Menu Baru",
                            width=float("inf"),
                            bgcolor=PRIMARY,
                            color=BG_CARD,
                            on_click=lambda e: buka_dialog_menu(e, None),
                        ),
                        wadah_kartu,
                    ],
                ),
            ),
        ],
    )
