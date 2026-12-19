import os
import secrets
import unittest
from unittest.mock import patch

from app import app, cf_combine
from database_config import connect


class BasicTests(unittest.TestCase):
    def test_routes(self):
        client = app.test_client()
        self.assertEqual(client.get("/").status_code, 200)
        with client.get("/static/style.css") as response:
            self.assertEqual(response.status_code, 200)
        self.assertEqual(client.get("/dashboard").status_code, 302)
        self.assertEqual(client.post("/", data={}).status_code, 400)
        self.assertEqual(client.get("/logout").status_code, 405)
        self.assertAlmostEqual(cf_combine(.8, .7), .94)

    def test_cloud_connection(self):
        with patch.dict(os.environ, dict(VERCEL="1", MYSQL_HOST="db.example.invalid",
                        MYSQL_USER="test", MYSQL_PASSWORD="test", MYSQL_CA_PEM="")), \
                patch("database_config.mysql.connector.connect") as connector:
            connect()
            opts = connector.call_args.kwargs
            self.assertTrue(opts["ssl_verify_cert"] and opts["ssl_verify_identity"])


@unittest.skipUnless(os.getenv("TEST_DISPOSABLE_MYSQL") == "yes", "Memerlukan MySQL uji kosong")
class FlowTests(unittest.TestCase):
    def test_flow(self):
        client = app.test_client()
        email = secrets.token_hex(8) + "@example.invalid"
        password = secrets.token_urlsafe(20)

        def post(path, **fields):
            with client.session_transaction() as session:
                fields["_csrf"] = session["_csrf"]
            return client.post(path, data=fields, follow_redirects=True)

        client.get("/")
        r = post("/", tipe_user="baru", email=email, nama="Contoh", telepon="0000000000",
                 password=password)
        self.assertEqual(r.request.path, "/dashboard")
        self.assertIn(b"G1", client.get("/tes").data)
        self.assertEqual(post("/diagnosa", cf_G1="9").status_code, 400)
        self.assertIn(b"94.0%", post("/diagnosa", cf_G1="1.0", cf_G2="1.0").data)
        self.assertIn(b"Power Supply rusak", client.get("/dashboard").data)
        post("/logout")
        self.assertEqual(post("/", tipe_user="lama", email=email, password="salah").status_code, 401)
        self.assertEqual(post("/", tipe_user="lama", email=email, password=password).request.path,
                         "/dashboard")
        with connect() as db, db.cursor() as cursor:
            cursor.execute("SELECT password_hash FROM users WHERE email=%s", (email,))
            self.assertNotEqual(cursor.fetchone()[0], password)
            cursor.execute("SELECT COUNT(*) FROM riwayat_konsultasi WHERE email=%s", (email,))
            self.assertEqual(cursor.fetchone()[0], 1)
