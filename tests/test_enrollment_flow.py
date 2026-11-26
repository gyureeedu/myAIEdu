import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fastapi.testclient import TestClient  # noqa: E402

from back.app import create_app  # noqa: E402


class EduTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.client = TestClient(create_app(Path(self.tmp.name) / "test.db"))

    def tearDown(self):
        self.tmp.cleanup()

    def apply(self, phone, cohort_id=1, name="홍길동"):
        return self.client.post("/api/apply", json={
            "name": name, "phone": phone, "cohort_id": cohort_id, "persona": "manager"})

    def test_curriculum_has_8_weeks(self):
        data = self.client.get("/api/curriculum").json()
        self.assertEqual([l["week_no"] for l in data["lessons"]], list(range(1, 9)))
        self.assertTrue(all(l["safety_topic"] for l in data["lessons"]))

    def test_lesson_not_found(self):
        r = self.client.get("/api/curriculum/9")
        self.assertEqual(r.status_code, 404)
        self.assertIn("error", r.json())

    def test_index_page(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("8주", r.text)

    def test_apply_and_duplicate(self):
        r = self.apply("010-1234-5678")
        self.assertEqual(r.status_code, 201)
        r2 = self.apply("01012345678")  # 같은 번호, 다른 표기
        self.assertEqual(r2.status_code, 409)
        self.assertIn("이미 신청", r2.json()["error"])

    def test_invalid_phone(self):
        r = self.apply("123")
        self.assertEqual(r.status_code, 422)
        self.assertIn("연락처", r.json()["error"])

    def test_capacity_full(self):
        cohorts = self.client.get("/api/cohorts").json()
        cap = cohorts[0]["capacity"]
        for i in range(cap):
            self.assertEqual(self.apply(f"010-0000-{i:04d}", cohorts[0]["id"], f"수강생{i}").status_code, 201)
        r = self.apply("010-9999-9999", cohorts[0]["id"])
        self.assertEqual(r.status_code, 409)
        self.assertIn("정원", r.json()["error"])
        after = self.client.get("/api/cohorts").json()[0]
        self.assertEqual(after["remaining"], 0)

    def test_cancel_frees_seat_and_reapply(self):
        enr = self.apply("010-1111-2222").json()
        self.client.delete(f"/api/enrollments/{enr['id']}")
        self.assertEqual(self.client.get("/api/cohorts").json()[0]["remaining"], 12)
        self.assertEqual(self.apply("010-1111-2222").status_code, 201)

    def test_attendance_and_roster(self):
        enr = self.apply("010-3333-4444").json()
        r = self.client.put(f"/api/enrollments/{enr['id']}/attendance/1")
        self.assertEqual(r.status_code, 200)
        roster = self.client.get(f"/api/cohorts/{enr['cohort_id']}/roster").json()
        self.assertEqual(roster[0]["attended_count"], 1)
        self.assertEqual(roster[0]["attendance_rate"], 12)

    # ---- 리팩토링 후 추가 ----------------------------------------------

    def test_front_assets_served(self):
        for path in ("/assets/css/style.css", "/assets/js/main.js", "/assets/js/api.js"):
            self.assertEqual(self.client.get(path).status_code, 200, path)

    def test_apply_rejected_rolls_back_new_student(self):
        cohort = self.client.get("/api/cohorts").json()[0]
        for i in range(cohort["capacity"]):
            self.apply(f"010-0000-{i:04d}", cohort["id"])
        self.assertEqual(self.apply("010-7777-7777", cohort["id"]).status_code, 409)
        found = self.client.get("/api/students", params={"q": "7777-7777"}).json()
        self.assertEqual(found, [])  # 신청이 거절되면 수강생 생성도 롤백된다

    def test_patch_student_validates(self):
        sid = self.client.post("/api/students", json={"name": "김", "phone": "010-5555-6666"}).json()["id"]
        for body, word in (({"persona": "x"}, "유형"), ({"age_group": "60s"}, "연령대"),
                           ({"name": "  "}, "이름")):
            r = self.client.patch(f"/api/students/{sid}", json=body)
            self.assertEqual(r.status_code, 422, body)
            self.assertIn(word, r.json()["error"])
        r = self.client.patch(f"/api/students/{sid}", json={"industry": "영업"})
        self.assertEqual(r.json()["industry"], "영업")

    def test_duplicate_student_phone(self):
        body = {"name": "김", "phone": "010-5555-6666"}
        self.client.post("/api/students", json=body)
        r = self.client.post("/api/students", json=body)
        self.assertEqual(r.status_code, 409)
        self.assertIn("이미 등록된 연락처", r.json()["error"])


if __name__ == "__main__":
    unittest.main()
