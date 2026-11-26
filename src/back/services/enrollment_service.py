from ..domain import rules
from ..domain.errors import NotFound
from .student_service import StudentService


class EnrollmentService:
    def __init__(self, uow):
        self.uow = uow

    # ---- 신청 -----------------------------------------------------------

    def enroll(self, student_id: int, cohort_id: int) -> dict:
        StudentService(self.uow).get(student_id)  # 없으면 404
        with self.uow.transaction():
            return self._enroll_in_tx(student_id, cohort_id)

    def apply(self, data: dict) -> dict:
        """웹 신청 폼: 연락처로 수강생을 찾거나 만들고, 같은 트랜잭션에서 기수에 신청한다.

        수강생 생성과 신청이 한 트랜잭션이라서, 정원 초과로 신청이 거절되면
        방금 만든 수강생도 함께 롤백된다.
        """
        with self.uow.transaction():
            student_id = self.uow.students.find_id_by_phone(data["phone"])
            if student_id is None:
                student_id = self.uow.students.insert(data)
            result = self._enroll_in_tx(student_id, data["cohort_id"])
        result["student_name"] = data["name"]
        return result

    def _enroll_in_tx(self, student_id: int, cohort_id: int) -> dict:
        """반드시 transaction() 안에서 호출한다. 정원 확인과 삽입이 같은 잠금 안에 있어야
        동시에 들어온 신청이 마지막 자리를 둘 다 차지하지 못한다."""
        cohort = self.uow.cohorts.get(cohort_id)
        if not cohort:
            raise NotFound("기수를 찾을 수 없습니다.")
        existing = self.uow.enrollments.find(student_id, cohort_id)
        rules.ensure_enrollable(
            cohort_status=cohort["status"],
            already_active=bool(existing) and existing["status"] == "active",
            enrolled=self.uow.enrollments.count_active(cohort_id),
            capacity=cohort["capacity"],
        )
        if existing:
            self.uow.enrollments.reactivate(existing["id"])
            enrollment_id = existing["id"]
        else:
            enrollment_id = self.uow.enrollments.insert(student_id, cohort_id)
        return {
            "id": enrollment_id, "student_id": student_id, "cohort_id": cohort_id,
            "cohort_name": cohort["name"], "start_date": cohort["start_date"], "status": "active",
        }

    def cancel(self, enrollment_id: int) -> dict:
        if not self.uow.enrollments.get(enrollment_id):
            raise NotFound("신청 내역을 찾을 수 없습니다.")
        self.uow.enrollments.set_status(enrollment_id, "cancelled")
        return {"id": enrollment_id, "status": "cancelled"}

    # ---- 출석 -----------------------------------------------------------

    def set_attendance(self, enrollment_id: int, week_no: int, attended: bool) -> dict:
        enrollment = self.uow.enrollments.get(enrollment_id)
        if not enrollment:
            raise NotFound("신청 내역을 찾을 수 없습니다.")
        rules.ensure_attendance_recordable(enrollment["status"])
        lesson = self.uow.courses.lesson_by_week(week_no)
        if not lesson:
            raise NotFound(f"{week_no}주차 커리큘럼이 없습니다.")
        self.uow.enrollments.upsert_attendance(enrollment_id, lesson["id"], attended)
        return {"enrollment_id": enrollment_id, "week_no": week_no, "attended": attended}

    def roster(self, cohort_id: int) -> list[dict]:
        if not self.uow.cohorts.get(cohort_id):
            raise NotFound("기수를 찾을 수 없습니다.")
        total = self.uow.courses.count_lessons()
        rows = self.uow.enrollments.roster(cohort_id)
        for r in rows:
            r["attendance_rate"] = rules.attendance_rate(r["attended_count"], total)
        return rows
