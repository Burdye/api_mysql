"""Flask CRUD API for the laundry MySQL database."""
import os
from contextlib import closing
from datetime import date, datetime
from decimal import Decimal

from dotenv import load_dotenv
from flask import Flask, g, jsonify, request
import mysql.connector
from mysql.connector import Error, IntegrityError

load_dotenv()
app = Flask(__name__)
app.url_map.redirect_defaults = False

# Table and column names are fixed here. Values are supplied separately to SQL.
RESOURCES = {
    "users": {
        "id": "id_user",
        "fields": ("nama_karyawan", "username","password", "role"),
        "required": ("nama_karyawan", "username", "password", "role"),
    },
    "pelanggan": {
        "id": "id_pelanggan",
        "fields": ("nama_pelanggan", "no_hp", "alamat"),
        "required": ("nama_pelanggan", "no_hp"),
    },
    "layanan": {
        "id": "id_layanan",
        "fields": ("nama_layanan", "satuan", "harga", "estimasi_jam"),
        "required": ("nama_layanan", "satuan", "harga"),
    },
    "transaksi": {
        "id": "id_transaksi",
        "fields": ("kode_nota", "id_pelanggan", "id_user", "tgl_masuk",
                   "tgl_estimasi_selesai", "total_biaya", "status_cucian",
                   "status_pembayaran"),
        "required": ("kode_nota", "id_pelanggan", "id_user", "tgl_estimasi_selesai"),
    },
    "detail_transaksi": {
        "id": "id_detail",
        "fields": ("id_transaksi", "id_layanan", "kuantitas", "subtotal", "catatan"),
        "required": ("id_transaksi", "id_layanan", "kuantitas", "subtotal"),
    },
    "pembayaran": {
        "id": "id_pembayaran",
        "fields": ("id_transaksi", "tgl_bayar", "metode", "nominal_bayar"),
        "required": ("id_transaksi", "metode", "nominal_bayar"),
    },
    "aturan_denda": {
        "id": "id_aturan_denda",
        "fields": ("denda_per_hari", "masa_tenggang_hari", "aktif"),
        "required": ("denda_per_hari",),
    },
    "denda_transaksi": {
        "id": "id_denda",
        "fields": ("id_transaksi", "jumlah_hari_terlambat", "nominal_denda",
                   "tgl_dikenakan", "status_denda"),
        "required": ("id_transaksi", "jumlah_hari_terlambat", "nominal_denda"),
    },
}


def get_db():
    if "db" not in g:
        g.db = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("DATABASE_NAME", "db_laundry"),
        )
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def json_value(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    raise TypeError(f"Unsupported value: {type(value).__name__}")


app.json.default = json_value


def resource_config(resource):
    return RESOURCES.get(resource)


def payload_for(config, creating=False):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return None, (jsonify(message="Body harus berupa objek JSON."), 400)
    unknown = set(data) - set(config["fields"])
    if unknown:
        return None, (jsonify(message="Field tidak dikenal.", fields=sorted(unknown)), 400)
    if creating:
        missing = [field for field in config["required"] if data.get(field) is None]
        if missing:
            return None, (jsonify(message="Field wajib belum diisi.", fields=missing), 400)
    return data, None


@app.route("/check")
def check():
    try:
        with closing(get_db().cursor()) as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return jsonify(message="MySQL connection is healthy.")
    except Error:
        return jsonify(message="Koneksi MySQL gagal."), 503


@app.route("/create", defaults={"resource": "pelanggan"}, methods=["POST"])
@app.route("/<resource>/create", methods=["POST"])
def create(resource):
    config = resource_config(resource)
    if config is None:
        return jsonify(message="Tabel tidak ditemukan."), 404
    data, error = payload_for(config, creating=True)
    if error:
        return error
    columns = list(data)
    names = ", ".join(f"`{field}`" for field in columns)
    placeholders = ", ".join(["%s"] * len(columns))
    db = get_db()
    with closing(db.cursor()) as cursor:
        cursor.execute(f"INSERT INTO `{resource}` ({names}) VALUES ({placeholders})",
                       tuple(data[field] for field in columns))
        new_id = cursor.lastrowid
    db.commit()
    return jsonify(message="Data berhasil dibuat.", id=new_id), 201


@app.route("/read", defaults={"resource": "pelanggan"})
@app.route("/<resource>/read")
def read(resource):
    config = resource_config(resource)
    if config is None:
        return jsonify(message="Tabel tidak ditemukan."), 404

    fields = config["fields"]

    # Sembunyikan password ketika membaca data users
    if resource == "users":
        fields = tuple(field for field in fields if field != "password")

    columns = ", ".join(
        f"`{field}`" for field in (config["id"], *fields)
    )

    with closing(get_db().cursor(dictionary=True)) as cursor:
        cursor.execute(
            f"SELECT {columns} FROM `{resource}` ORDER BY `{config['id']}` DESC"
        )
        records = cursor.fetchall()

    return jsonify(records)


@app.route("/update/<int:id>", defaults={"resource": "pelanggan"}, methods=["PUT"])
@app.route("/<resource>/update/<int:id>", methods=["PUT"])
def update(resource, id):
    config = resource_config(resource)
    if config is None:
        return jsonify(message="Tabel tidak ditemukan."), 404
    data, error = payload_for(config)
    if error:
        return error
    assignments = ", ".join(f"`{field}` = %s" for field in data)
    db = get_db()
    with closing(db.cursor()) as cursor:
        cursor.execute(f"SELECT `{config['id']}` FROM `{resource}` WHERE `{config['id']}` = %s",
                       (id,))
        if cursor.fetchone() is None:
            return jsonify(message="Data tidak ditemukan."), 404
        cursor.execute(f"UPDATE `{resource}` SET {assignments} WHERE `{config['id']}` = %s",
                       (*data.values(), id))
    db.commit()
    return jsonify(message="Data berhasil diperbarui.")


@app.route("/delete/<int:id>", defaults={"resource": "pelanggan"}, methods=["DELETE"])
@app.route("/<resource>/delete/<int:id>", methods=["DELETE"])
def delete(resource, id):
    config = resource_config(resource)
    if config is None:
        return jsonify(message="Tabel tidak ditemukan."), 404
    db = get_db()
    with closing(db.cursor()) as cursor:
        cursor.execute(f"DELETE FROM `{resource}` WHERE `{config['id']}` = %s", (id,))
        deleted = cursor.rowcount
    db.commit()
    if not deleted:
        return jsonify(message="Data tidak ditemukan."), 404
    return jsonify(message="Data berhasil dihapus.")


@app.errorhandler(IntegrityError)
def integrity_error(_error):
    db = g.get("db")
    if db is not None:
        db.rollback()
    return jsonify(message="Data bertentangan dengan aturan database, misalnya nilai unik atau relasi tabel."), 409


@app.errorhandler(Error)
def database_error(_error):
    db = g.get("db")
    if db is not None:
        db.rollback()
    return jsonify(message="Operasi database gagal. Periksa koneksi dan tipe data."), 500


if __name__ == "__main__":
    app.run()
