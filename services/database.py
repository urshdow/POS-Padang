"""Penyimpanan lokal SQLite untuk akun, menu, pesanan, dan pembayaran."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from uuid import uuid4


ROOT_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = ROOT_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "pos_padang.db"

DEFAULT_PENJUAL = {
    "nama": "RM Padang Sinar Minang",
    "identifier": "penjual@padang.com",
    "password": "padang123",
    "role": "penjual",
}

DEFAULT_RESTORAN = {
    "id": "R01",
    "nama": "Warung Padang Sederhana",
    "kategori": "Masakan Padang",
    "rating": "4.8",
    "latitude": -7.9797,
    "longitude": 112.6304,
}

MENU_AWAL = [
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
    {"id": "M030", "nama": "Kopi Hitam", "kategori": "Minuman", "harga": 10000, "gambar": "Menu/kopihitam.jpg"},
]


def connect():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def _database():
    connection = connect()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def _hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        100_000,
    ).hex()
    return f"{salt}${digest}"


def _verify_password(password: str, stored_hash: str) -> bool:
    if not stored_hash or "$" not in stored_hash:
        return False
    salt_hex, expected_hex = stored_hash.split("$", 1)
    try:
        salt_bytes = bytes.fromhex(salt_hex)
    except ValueError:
        return False
    candidate_hex = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_bytes,
        100_000,
    ).hex()
    return hmac.compare_digest(candidate_hex, expected_hex)


def _ensure_columns(db: sqlite3.Connection, table_name: str, columns: dict[str, str]):
    existing = {
        row["name"]
        for row in db.execute(f"PRAGMA table_info({table_name})").fetchall()
    }
    for col_name, col_def in columns.items():
        if col_name not in existing:
            db.execute(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_def}")


def init_database(menu_seed=None):
    """Buat tabel, migrasi kolom baru, dan tambahkan data awal tanpa duplikasi."""
    with _database() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL,
                identifier TEXT NOT NULL,
                no_hp TEXT NOT NULL DEFAULT '',
                alamat TEXT NOT NULL DEFAULT '',
                password_hash TEXT NOT NULL DEFAULT '',
                role TEXT NOT NULL CHECK (role IN ('user', 'penjual')),
                dibuat_pada TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(identifier, role)
            );

            CREATE TABLE IF NOT EXISTS restaurants (
                id TEXT PRIMARY KEY,
                nama TEXT NOT NULL,
                kategori TEXT NOT NULL,
                rating TEXT NOT NULL DEFAULT '4.8',
                latitude REAL NOT NULL DEFAULT 0.0,
                longitude REAL NOT NULL DEFAULT 0.0,
                aktif INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS menus (
                id TEXT PRIMARY KEY,
                nama TEXT NOT NULL,
                kategori TEXT NOT NULL,
                harga INTEGER NOT NULL CHECK (harga >= 0),
                gambar TEXT NOT NULL DEFAULT '',
                stok INTEGER NOT NULL DEFAULT 50 CHECK (stok >= 0),
                aktif INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kode TEXT NOT NULL UNIQUE,
                user_id INTEGER NOT NULL,
                penjual_id INTEGER,
                sumber TEXT NOT NULL DEFAULT 'pembeli',
                nama_pelanggan TEXT NOT NULL DEFAULT '',
                catatan TEXT NOT NULL DEFAULT '',
                tanggal TEXT NOT NULL,
                total INTEGER NOT NULL CHECK (total >= 0),
                status TEXT NOT NULL DEFAULT 'Masuk',
                restoran TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (penjual_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS order_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                menu_id TEXT,
                nama_menu TEXT NOT NULL,
                harga_satuan INTEGER NOT NULL,
                jumlah INTEGER NOT NULL CHECK (jumlah > 0),
                subtotal INTEGER NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                FOREIGN KEY (menu_id) REFERENCES menus(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL UNIQUE,
                metode TEXT NOT NULL,
                jumlah_bayar INTEGER NOT NULL,
                uang_diterima INTEGER NOT NULL DEFAULT 0,
                kembalian INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id, tanggal);
            CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
            """
        )

        # Migrasi aman untuk database versi lama yang sudah ada di disk.
        _ensure_columns(
            db,
            "users",
            {
                "no_hp": "TEXT NOT NULL DEFAULT ''",
                "alamat": "TEXT NOT NULL DEFAULT ''",
                "password_hash": "TEXT NOT NULL DEFAULT ''",
            },
        )
        _ensure_columns(
            db,
            "orders",
            {
                "penjual_id": "INTEGER",
                "sumber": "TEXT NOT NULL DEFAULT 'pembeli'",
                "nama_pelanggan": "TEXT NOT NULL DEFAULT ''",
                "catatan": "TEXT NOT NULL DEFAULT ''",
            },
        )
        _ensure_columns(
            db,
            "payments",
            {
                "uang_diterima": "INTEGER NOT NULL DEFAULT 0",
                "kembalian": "INTEGER NOT NULL DEFAULT 0",
            },
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_orders_sumber ON orders(sumber, status)")

        # Pastikan akun penjual resmi (penjual@padang.com) tersedia di database.
        penjual_resmi = db.execute(
            "SELECT id FROM users WHERE LOWER(identifier) = LOWER(?) AND role = 'penjual' LIMIT 1",
            (DEFAULT_PENJUAL["identifier"],),
        ).fetchone()
        if penjual_resmi is None:
            penjual_lama = db.execute(
                "SELECT id FROM users WHERE identifier = 'admin' AND role = 'penjual' LIMIT 1"
            ).fetchone()
            if penjual_lama is not None:
                db.execute(
                    """UPDATE users
                       SET nama = ?, identifier = ?, password_hash = ?
                       WHERE id = ?""",
                    (
                        DEFAULT_PENJUAL["nama"],
                        DEFAULT_PENJUAL["identifier"],
                        _hash_password(DEFAULT_PENJUAL["password"]),
                        penjual_lama["id"],
                    ),
                )
            else:
                db.execute(
                    """INSERT INTO users (nama, identifier, password_hash, role)
                       VALUES (?, ?, ?, 'penjual')""",
                    (
                        DEFAULT_PENJUAL["nama"],
                        DEFAULT_PENJUAL["identifier"],
                        _hash_password(DEFAULT_PENJUAL["password"]),
                    ),
                )

        db.execute(
            """INSERT OR IGNORE INTO restaurants
               (id, nama, kategori, rating, latitude, longitude, aktif)
               VALUES (:id, :nama, :kategori, :rating, :latitude, :longitude, 1)""",
            DEFAULT_RESTORAN,
        )

        seed_menu = MENU_AWAL if menu_seed is None else menu_seed
        if seed_menu:
            db.executemany(
                """INSERT OR IGNORE INTO menus (id, nama, kategori, harga, gambar)
                   VALUES (:id, :nama, :kategori, :harga, :gambar)""",
                seed_menu,
            )


def ambil_restoran():
    """Ambil data restoran aktif dari database SQLite."""
    with _database() as db:
        row = db.execute(
            """SELECT id, nama, kategori, rating, latitude, longitude
               FROM restaurants
               WHERE aktif = 1
               ORDER BY rowid LIMIT 1"""
        ).fetchone()
        return dict(row) if row else dict(DEFAULT_RESTORAN)


def daftar_pembeli(nama, identifier, password, no_hp="", alamat=""):
    """Daftarkan akun pembeli baru ke SQLite dengan kata sandi ter-hash."""
    nama = (nama or "").strip()
    identifier = (identifier or "").strip().lower()
    no_hp = (no_hp or "").strip()
    alamat = (alamat or "").strip()
    password = password or ""

    if not nama:
        raise ValueError("Nama lengkap harus diisi.")
    if not identifier:
        raise ValueError("Email atau nomor HP harus diisi.")
    if len(password) < 4:
        raise ValueError("Kata sandi minimal 4 karakter.")

    if not no_hp and identifier.replace("+", "").replace("-", "").isdigit():
        no_hp = identifier

    with _database() as db:
        existing = db.execute(
            "SELECT id FROM users WHERE LOWER(identifier) = LOWER(?)",
            (identifier,),
        ).fetchone()
        if existing is not None:
            raise ValueError("Email atau nomor HP sudah terdaftar. Silakan masuk.")

        cursor = db.execute(
            """INSERT INTO users (nama, identifier, no_hp, alamat, password_hash, role)
               VALUES (?, ?, ?, ?, ?, 'user')""",
            (nama, identifier, no_hp, alamat, _hash_password(password)),
        )
        row = db.execute(
            "SELECT id, nama, identifier, no_hp, alamat, role, dibuat_pada FROM users WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()
        return dict(row)


def login_pengguna(identifier, password, role=None):
    """Autentikasi pengguna dari tabel users SQLite (role ditentukan otomatis jika None)."""
    identifier = (identifier or "").strip()
    password = password or ""
    if not identifier:
        raise ValueError("Email atau nomor HP harus diisi.")
    if not password:
        raise ValueError("Kata sandi harus diisi.")

    with _database() as db:
        if role is None:
            row = db.execute(
                """SELECT id, nama, identifier, no_hp, alamat, password_hash, role, dibuat_pada
                   FROM users
                   WHERE LOWER(identifier) = LOWER(?)
                   ORDER BY CASE WHEN role = 'penjual' THEN 0 ELSE 1 END
                   LIMIT 1""",
                (identifier,),
            ).fetchone()
        else:
            row = db.execute(
                """SELECT id, nama, identifier, no_hp, alamat, password_hash, role, dibuat_pada
                   FROM users
                   WHERE LOWER(identifier) = LOWER(?) AND role = ?""",
                (identifier, role),
            ).fetchone()

        if row is None:
            if role == "penjual":
                raise ValueError("Akun penjual tidak ditemukan.")
            raise ValueError("Akun belum terdaftar. Silakan buat akun terlebih dahulu.")

        if not _verify_password(password, row["password_hash"]):
            raise ValueError("Kata sandi salah.")

        user = dict(row)
        user.pop("password_hash", None)
        return user


def simpan_pengguna(identifier, nama, role, password=None):
    """Simpan atau perbarui pengguna (helper kompatibilitas)."""
    identifier = (identifier or "").strip().lower()
    nama = (nama or identifier).strip()
    if not identifier:
        raise ValueError("Email atau nomor HP harus diisi.")
    password_hash = _hash_password(password) if password else ""
    with _database() as db:
        db.execute(
            """INSERT INTO users (identifier, nama, password_hash, role) VALUES (?, ?, ?, ?)
               ON CONFLICT(identifier, role) DO UPDATE SET
                   nama = excluded.nama,
                   password_hash = CASE
                       WHEN excluded.password_hash != '' THEN excluded.password_hash
                       ELSE users.password_hash
                   END""",
            (identifier, nama, password_hash, role),
        )
        row = db.execute(
            "SELECT id FROM users WHERE LOWER(identifier) = LOWER(?) AND role = ?",
            (identifier, role),
        ).fetchone()
        return row["id"]


def ambil_menu(hanya_aktif=True):
    query = "SELECT id, nama, kategori, harga, gambar, stok, aktif FROM menus"
    if hanya_aktif:
        query += " WHERE aktif = 1"
    query += " ORDER BY rowid"
    with _database() as db:
        return [dict(row) for row in db.execute(query)]


def ubah_stok_menu(menu_id, stok_baru):
    with _database() as db:
        db.execute(
            "UPDATE menus SET stok = ? WHERE id = ?",
            (max(0, int(stok_baru)), str(menu_id)),
        )


def tambah_menu(nama, kategori, harga, stok=50, gambar=""):
    """Tambah menu baru ke tabel menus SQLite."""
    nama = (nama or "").strip()
    kategori = (kategori or "").strip() or "Lainnya"
    gambar = (gambar or "").strip()
    if not nama:
        raise ValueError("Nama menu harus diisi.")
    harga_int = int(harga)
    stok_int = int(stok)
    if harga_int < 0 or stok_int < 0:
        raise ValueError("Harga dan stok tidak boleh bernilai negatif.")

    menu_id = f"M-{uuid4().hex[:6].upper()}"
    with _database() as db:
        db.execute(
            """INSERT INTO menus (id, nama, kategori, harga, gambar, stok, aktif)
               VALUES (?, ?, ?, ?, ?, ?, 1)""",
            (menu_id, nama, kategori, harga_int, gambar, stok_int),
        )
        row = db.execute(
            "SELECT id, nama, kategori, harga, gambar, stok, aktif FROM menus WHERE id = ?",
            (menu_id,),
        ).fetchone()
        return dict(row)


def ubah_menu(menu_id, nama, kategori, harga, stok, gambar=None):
    """Perbarui data menu di SQLite."""
    nama = (nama or "").strip()
    kategori = (kategori or "").strip() or "Lainnya"
    if not nama:
        raise ValueError("Nama menu harus diisi.")
    harga_int = int(harga)
    stok_int = int(stok)
    if harga_int < 0 or stok_int < 0:
        raise ValueError("Harga dan stok tidak boleh bernilai negatif.")

    with _database() as db:
        if gambar is None:
            db.execute(
                """UPDATE menus SET nama = ?, kategori = ?, harga = ?, stok = ?
                   WHERE id = ?""",
                (nama, kategori, harga_int, stok_int, str(menu_id)),
            )
        else:
            db.execute(
                """UPDATE menus SET nama = ?, kategori = ?, harga = ?, stok = ?, gambar = ?
                   WHERE id = ?""",
                (nama, kategori, harga_int, stok_int, gambar.strip(), str(menu_id)),
            )


def hapus_menu(menu_id):
    """Nonaktifkan menu (soft-delete) agar riwayat pesanan tetap aman."""
    with _database() as db:
        db.execute("UPDATE menus SET aktif = 0 WHERE id = ?", (str(menu_id),))


def buat_pesanan(
    user_id,
    data_pembayaran,
    nama_restoran,
    sumber="pembeli",
    penjual_id=None,
    nama_pelanggan="",
    status_awal="Masuk",
    catatan="",
):
    """Simpan pesanan, kurangi stok menu, rincian menu, dan pembayaran dalam satu transaksi."""
    items = data_pembayaran.get("items", [])
    if not items:
        raise ValueError("Pesanan harus memiliki minimal satu menu.")
    if status_awal not in ("Masuk", "Diproses", "Pesanan Selesai"):
        raise ValueError("Status awal pesanan tidak dikenal.")
    if sumber not in ("pembeli", "penjual"):
        raise ValueError("Sumber pesanan harus 'pembeli' atau 'penjual'.")

    kode = f"ORD-{datetime.now():%y%m%d}-{uuid4().hex[:6].upper()}"
    tanggal = datetime.now().astimezone().isoformat(timespec="seconds")
    metode = data_pembayaran.get("metode", "Tunai")
    status_bayar = (
        "Menunggu verifikasi" if metode == "QRIS" and sumber == "pembeli" else "Dibayar"
    )
    total = int(data_pembayaran["total"])
    uang_diterima = int(data_pembayaran.get("uang_diterima", total))
    kembalian = int(data_pembayaran.get("kembalian", max(0, uang_diterima - total)))

    with _database() as db:
        if not nama_pelanggan:
            row_user = db.execute(
                "SELECT nama FROM users WHERE id = ?", (user_id,)
            ).fetchone()
            nama_pelanggan = row_user["nama"] if row_user else "Pelanggan"

        cursor = db.execute(
            """INSERT INTO orders
               (kode, user_id, penjual_id, sumber, nama_pelanggan, catatan, tanggal, total, status, restoran)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                kode,
                user_id,
                penjual_id,
                sumber,
                nama_pelanggan.strip(),
                (catatan or "").strip(),
                tanggal,
                total,
                status_awal,
                nama_restoran,
            ),
        )
        order_id = cursor.lastrowid

        for item in items:
            menu_id = item.get("id")
            jumlah = int(item["jumlah"])
            if jumlah <= 0:
                raise ValueError(f"Jumlah item {item['nama']} harus lebih dari 0.")

            if menu_id is not None:
                row_menu = db.execute(
                    "SELECT nama, stok FROM menus WHERE id = ? AND aktif = 1",
                    (str(menu_id),),
                ).fetchone()
                if row_menu is None:
                    raise ValueError(f"Menu {item['nama']} sudah tidak tersedia.")
                if row_menu["stok"] < jumlah:
                    raise ValueError(
                        f"Stok {row_menu['nama']} tidak mencukupi (tersisa {row_menu['stok']})."
                    )
                db.execute(
                    "UPDATE menus SET stok = stok - ? WHERE id = ?",
                    (jumlah, str(menu_id)),
                )

            db.execute(
                """INSERT INTO order_details
                   (order_id, menu_id, nama_menu, harga_satuan, jumlah, subtotal)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    order_id,
                    menu_id,
                    item["nama"],
                    int(item["harga"]),
                    jumlah,
                    int(item["total"]),
                ),
            )

        db.execute(
            """INSERT INTO payments
               (order_id, metode, jumlah_bayar, uang_diterima, kembalian, status)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (order_id, metode, total, uang_diterima, kembalian, status_bayar),
        )
    return kode


def buat_pesanan_kasir(
    penjual_id,
    items,
    metode="Tunai",
    uang_diterima=None,
    nama_pelanggan="Pelanggan Kasir",
    nama_restoran="RM Padang Sinar Minang",
    catatan="",
):
    """Catat pesanan langsung dari kasir penjual ke SQLite dan kurangi stok."""
    if penjual_id is None:
        with _database() as db:
            row = db.execute(
                "SELECT id FROM users WHERE role = 'penjual' LIMIT 1"
            ).fetchone()
            if row is None:
                raise ValueError("Akun penjual tidak ditemukan.")
            penjual_id = row["id"]

    normalized_items = []
    total = 0
    for item in items:
        jumlah = int(item["jumlah"])
        if jumlah <= 0:
            continue
        harga = int(item["harga"])
        subtotal = harga * jumlah
        total += subtotal
        normalized_items.append(
            {
                "id": item.get("id"),
                "nama": item["nama"],
                "harga": harga,
                "jumlah": jumlah,
                "total": subtotal,
            }
        )

    if not normalized_items:
        raise ValueError("Pilih minimal satu menu untuk transaksi kasir.")

    bayar = total if uang_diterima is None else int(uang_diterima)
    if metode == "Tunai" and bayar < total:
        raise ValueError("Nominal uang tunai kurang dari total transaksi.")

    data_pembayaran = {
        "items": normalized_items,
        "total": total,
        "metode": metode,
        "uang_diterima": bayar,
        "kembalian": max(0, bayar - total),
    }

    return buat_pesanan(
        user_id=penjual_id,
        data_pembayaran=data_pembayaran,
        nama_restoran=nama_restoran,
        sumber="penjual",
        penjual_id=penjual_id,
        nama_pelanggan=(nama_pelanggan or "Pelanggan Kasir").strip(),
        status_awal="Pesanan Selesai",
        catatan=catatan,
    )


def ambil_pesanan(user_id=None, status=None, sumber=None, penjual_id=None):
    query = """SELECT o.id, o.kode, o.user_id, o.penjual_id, o.sumber,
                      CASE
                          WHEN o.nama_pelanggan != '' THEN o.nama_pelanggan
                          ELSE u.nama
                      END AS pembeli,
                      o.catatan, o.tanggal, o.total, o.status, o.restoran,
                      COALESCE(p.metode, 'Tunai') AS metode,
                      COALESCE(p.status, 'Dibayar') AS status_bayar,
                      COALESCE(p.uang_diterima, o.total) AS uang_diterima,
                      COALESCE(p.kembalian, 0) AS kembalian,
                      COALESCE(
                          (SELECT m.gambar
                           FROM order_details d2
                           JOIN menus m ON m.id = d2.menu_id
                           WHERE d2.order_id = o.id AND m.gambar != ''
                           ORDER BY d2.id LIMIT 1),
                          ''
                      ) AS gambar,
                      COALESCE(GROUP_CONCAT(d.jumlah || 'x ' || d.nama_menu, ', '), '') AS item
               FROM orders o
               JOIN users u ON u.id = o.user_id
               LEFT JOIN payments p ON p.order_id = o.id
               LEFT JOIN order_details d ON d.order_id = o.id"""
    clauses, params = [], []
    if user_id is not None:
        clauses.append("o.user_id = ?")
        params.append(user_id)
    if penjual_id is not None:
        clauses.append("o.penjual_id = ?")
        params.append(penjual_id)
    if status is not None:
        clauses.append("o.status = ?")
        params.append(status)
    if sumber is not None:
        clauses.append("o.sumber = ?")
        params.append(sumber)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " GROUP BY o.id ORDER BY o.id DESC"
    with _database() as db:
        rows = db.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def ubah_status_pesanan(order_id, status):
    if status not in ("Masuk", "Diproses", "Pesanan Selesai"):
        raise ValueError("Status pesanan tidak dikenal.")
    with _database() as db:
        db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
        if status == "Pesanan Selesai":
            db.execute(
                "UPDATE payments SET status = 'Dibayar' WHERE order_id = ?",
                (order_id,),
            )


def ambil_ringkasan_keuangan():
    """Hitung ringkasan pendapatan dan penjualan langsung dari SQLite."""
    hari_ini = datetime.now().astimezone().strftime("%Y-%m-%d")
    with _database() as db:
        ringkasan_hari = db.execute(
            """SELECT COUNT(*) AS jumlah_order,
                      COALESCE(SUM(total), 0) AS total_pendapatan
               FROM orders
               WHERE status = 'Pesanan Selesai' AND substr(tanggal, 1, 10) = ?""",
            (hari_ini,),
        ).fetchone()

        ringkasan_total = db.execute(
            """SELECT COUNT(*) AS jumlah_order,
                      COALESCE(SUM(total), 0) AS total_pendapatan,
                      COALESCE(AVG(total), 0) AS rata_rata
               FROM orders
               WHERE status = 'Pesanan Selesai'"""
        ).fetchone()

        sumber_rows = db.execute(
            """SELECT sumber, COUNT(*) AS jumlah, COALESCE(SUM(total), 0) AS total
               FROM orders
               WHERE status = 'Pesanan Selesai'
               GROUP BY sumber"""
        ).fetchall()
        per_sumber = {r["sumber"]: {"jumlah": r["jumlah"], "total": r["total"]} for r in sumber_rows}

        metode_rows = db.execute(
            """SELECT p.metode, COUNT(*) AS jumlah, COALESCE(SUM(o.total), 0) AS total
               FROM orders o
               JOIN payments p ON p.order_id = o.id
               WHERE o.status = 'Pesanan Selesai'
               GROUP BY p.metode"""
        ).fetchall()
        per_metode = {r["metode"]: {"jumlah": r["jumlah"], "total": r["total"]} for r in metode_rows}

        terlaris = db.execute(
            """SELECT d.nama_menu, SUM(d.jumlah) AS total_terjual
               FROM order_details d
               JOIN orders o ON o.id = d.order_id
               WHERE o.status = 'Pesanan Selesai'
               GROUP BY d.nama_menu
               ORDER BY total_terjual DESC
               LIMIT 1"""
        ).fetchone()

        pesanan_aktif = db.execute(
            "SELECT COUNT(*) AS jumlah FROM orders WHERE status != 'Pesanan Selesai'"
        ).fetchone()["jumlah"]

        return {
            "pendapatan_hari_ini": int(ringkasan_hari["total_pendapatan"]),
            "order_hari_ini": int(ringkasan_hari["jumlah_order"]),
            "total_pendapatan": int(ringkasan_total["total_pendapatan"]),
            "total_order_selesai": int(ringkasan_total["jumlah_order"]),
            "rata_rata_order": int(round(ringkasan_total["rata_rata"] or 0)),
            "menu_terlaris": (
                f"{terlaris['nama_menu']} ({terlaris['total_terjual']}x)"
                if terlaris
                else "Belum ada data"
            ),
            "pesanan_aktif": int(pesanan_aktif),
            "order_pembeli": per_sumber.get("pembeli", {"jumlah": 0, "total": 0}),
            "order_penjual": per_sumber.get("penjual", {"jumlah": 0, "total": 0}),
            "pembayaran_tunai": per_metode.get("Tunai", {"jumlah": 0, "total": 0}),
            "pembayaran_qris": per_metode.get("QRIS", {"jumlah": 0, "total": 0}),
        }
