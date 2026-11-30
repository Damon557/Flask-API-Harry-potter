import os
import unittest

# Must be set before the app imports config; in-memory DB never touches the real one.
os.environ["DEPLOY_DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test"

from hogwarts_inventory import app
from hogwarts_inventory.models import db, User

WAND = dict(name="Elder", description="d", price=10.5, spell_strenght="9", casting_time="1s",
            casting_speed="fast", dimensions="15in", weight="1oz", cost_of_production=2, series="DH")


class ApiTest(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.ctx = app.app_context()
        self.ctx.push()
        db.create_all()
        a, b = User("a@b.com", password="pw"), User("x@y.com", password="pw")
        db.session.add_all([a, b])
        db.session.commit()
        self.a = {"x-access-token": f"Bearer {a.token}"}
        self.b = {"x-access-token": b.token}  # bare token form
        self.c = app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def create(self):
        return self.c.post("/api/hogwarts", json=WAND, headers=self.a).get_json()["id"]

    def test_signup_and_signin(self):
        self.c.post("/signup", data={"email": "n@n.com", "password": "pw"})
        r = self.c.post("/signin", data={"email": "n@n.com", "password": "pw"})
        self.assertIn("profile", r.location)

    def test_token_required(self):
        self.assertEqual(self.c.get("/api/wands").status_code, 401)
        self.assertEqual(self.c.get("/api/wands", headers={"x-access-token": "Bearer nope"}).status_code, 401)

    def test_crud_round_trip(self):
        wid = self.create()
        got = self.c.get(f"/api/wands/{wid}", headers=self.a).get_json()
        self.assertEqual(got["casting_speed"], "fast")
        # send back what we got: field names must round-trip
        got.update(name="New")
        self.assertEqual(self.c.put(f"/api/wands/{wid}", json=got, headers=self.a).get_json()["name"], "New")
        self.assertEqual(self.c.delete(f"/api/wands/{wid}", headers=self.a).status_code, 200)
        self.assertEqual(self.c.get("/api/wands", headers=self.a).get_json(), [])

    def test_other_user_cannot_touch_wand(self):
        wid = self.create()
        self.assertEqual(self.c.get(f"/api/wands/{wid}", headers=self.b).status_code, 404)
        self.assertEqual(self.c.put(f"/api/wands/{wid}", json=WAND, headers=self.b).status_code, 404)
        self.assertEqual(self.c.delete(f"/api/wands/{wid}", headers=self.b).status_code, 404)
        self.assertEqual(self.c.get("/api/wands", headers=self.b).get_json(), [])

    def test_missing_fields_is_400(self):
        r = self.c.post("/api/hogwarts", json={"name": "x"}, headers=self.a)
        self.assertEqual(r.status_code, 400)
        self.assertIn("series", r.get_json()["missing"])
        self.assertEqual(self.c.post("/api/hogwarts", json=[1], headers=self.a).status_code, 400)


if __name__ == "__main__":
    unittest.main()
