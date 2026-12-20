"""Route tests using an in-memory SQL adapter. MySQL integration requires a server."""
import sqlite3
import unittest
from datetime import datetime
from decimal import Decimal
from unittest.mock import patch

from mysql.connector import IntegrityError

from app import app, RESOURCES


class TestCursor:
    def __init__(self, connection, dictionary=False):
        self.cursor = connection.cursor()
        self.dictionary = dictionary

    def execute(self, sql, values=()):
        self.cursor.execute(sql.replace("%s", "?"), values)

    def fetchone(self):
        row = self.cursor.fetchone()
        return dict(row) if self.dictionary and row is not None else row

    def fetchall(self):
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows] if self.dictionary else rows

    @property
    def lastrowid(self):
        return self.cursor.lastrowid

    @property
    def rowcount(self):
        return self.cursor.rowcount

    def close(self):
        self.cursor.close()


class TestConnection:
    def __init__(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.row_factory = sqlite3.Row
        for table, config in RESOURCES.items():
            fields = ", ".join(f"`{field}`" for field in config["fields"])
            self.connection.execute(
                f"CREATE TABLE `{table}` (`{config['id']}` INTEGER PRIMARY KEY, {fields})"
            )

    def cursor(self, dictionary=False):
        return TestCursor(self.connection, dictionary)

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def close(self):
        pass


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.db = TestConnection()
        self.patch = patch("app.get_db", return_value=self.db)
        self.patch.start()
        self.client = app.test_client()

    def tearDown(self):
        self.patch.stop()
        self.db.connection.close()

    def test_crud_all_resources(self):
        for table, config in RESOURCES.items():
            with self.subTest(table=table):
                prefix = "" if table == "pelanggan" else "/" + table
                payload = {field: 1 for field in config["required"]}
                response = self.client.post(prefix + "/create", json=payload)
                self.assertEqual(response.status_code, 201)
                id = response.json["id"]
                response = self.client.get(prefix + "/read")
                self.assertEqual(response.json[0][config["id"]], id)
                field = config["required"][0]
                response = self.client.put(f"{prefix}/update/{id}", json={field: 2})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(self.client.get(prefix + "/read").json[0][field], 2)
                self.assertEqual(self.client.delete(f"{prefix}/delete/{id}").status_code, 200)
                self.assertEqual(self.client.delete(f"{prefix}/delete/{id}").status_code, 404)
                self.assertEqual(self.client.put(f"{prefix}/update/{id}", json={field: 2}).status_code, 404)

    def test_validation_and_check(self):
        self.assertEqual(self.client.get("/check").status_code, 200)
        self.assertEqual(self.client.get("/pelanggan/read").status_code, 200)
        self.assertEqual(self.client.post("/pelanggan/create", json={}).status_code, 400)
        self.assertEqual(self.client.get("/unknown/read").status_code, 404)
        self.assertEqual(self.client.post("/create", json={}).status_code, 400)
        self.assertEqual(self.client.post("/create", json={"nama_pelanggan": "Andi"}).status_code, 400)
        self.assertEqual(self.client.put("/update/1", json={"unknown": 1}).status_code, 400)

    def test_integrity_error(self):
        with patch.object(TestCursor, "execute", side_effect=IntegrityError("test")):
            response = self.client.post("/create", json={"nama_pelanggan": "Andi", "no_hp": "0812"})
        self.assertEqual(response.status_code, 409)

    def test_json_types(self):
        with app.app_context():
            result = app.json.loads(app.json.dumps([Decimal("12.50"), datetime(2026, 1, 2, 3, 4)]))
        self.assertEqual(result, ["12.50", "2026-01-02T03:04:00"])

    def test_users_read_metadata(self):
        self.db.connection.execute("ALTER TABLE users ADD COLUMN password TEXT")
        response = self.client.post("/users/create", json={
            "nama_karyawan": "Andi", "username": "andi", "role": "kasir"
        })
        self.assertEqual(response.status_code, 201)
        self.db.connection.execute("UPDATE users SET password = ?", ("existing",))
        row = self.client.get("/users/read").json[0]
        self.assertEqual(row["username"], "andi")
        self.assertNotIn("password", row)


if __name__ == "__main__":
    unittest.main()
