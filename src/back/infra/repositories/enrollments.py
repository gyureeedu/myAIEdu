from typing import Optional


class EnrollmentRepository:
    """수강 신청(enrollments)과 출석(attendance)."""

    def __init__(self, conn):
        self.conn = conn

    # ---- 신청 -----------------------------------------------------------

    def get(self, enrollment_id: int) -> Optional[dict]:
        row = self.conn.execute(
            "SELECT * FROM enrollments WHERE id = ?", (enrollment_id,)
        ).fetchone()
        return dict(row) if row else None

    def find(self, student_id: int, cohort_id: int) -> Optional[dict]:
        row = self.conn.execute(
            "SELECT id, status FROM enrollments WHERE student_id = ? AND cohort_id = ?",
            (student_id, cohort_id),
        ).fetchone()
        return dict(row) if row else None

    def count_active(self, cohort_id: int) -> int:
        return self.conn.execute(
            "SELECT COUNT(*) FROM enrollments WHERE cohort_id = ? AND status = 'active'",
            (cohort_id,),
        ).fetchone()[0]

    def insert(self, student_id: int, cohort_id: int) -> int:
        return self.conn.execute(
            "INSERT INTO enrollments (student_id, cohort_id) VALUES (?, ?)",
            (student_id, cohort_id),
        ).lastrowid

    def reactivate(self, enrollment_id: int) -> None:
        """취소했던 신청을 되살린다. (student_id, cohort_id)가 UNIQUE라 새 행을 만들 수 없다."""
        self.conn.execute(
            "UPDATE enrollments SET status = 'active', enrolled_at = datetime('now') WHERE id = ?",
            (enrollment_id,),
        )

    def set_status(self, enrollment_id: int, status: str) -> None:
        self.conn.execute(
            "UPDATE enrollments SET status = ? WHERE id = ?", (status, enrollment_id)
        )

    def of_student(self, student_id: int) -> list[dict]:
        rows = self.conn.execute(
            "SELECT e.id, e.status, e.enrolled_at, c.name AS cohort_name, c.start_date "
            "FROM enrollments e JOIN cohorts c ON c.id = e.cohort_id "
            "WHERE e.student_id = ? ORDER BY e.id DESC",
            (student_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    # ---- 출석 -----------------------------------------------------------

    def upsert_attendance(self, enrollment_id: int, lesson_id: int, attended: bool) -> None:
        self.conn.execute(
            "INSERT INTO attendance (enrollment_id, lesson_id, attended) VALUES (?, ?, ?) "
            "ON CONFLICT(enrollment_id, lesson_id) DO UPDATE SET attended = excluded.attended",
            (enrollment_id, lesson_id, int(attended)),
        )

    def roster(self, cohort_id: int) -> list[dict]:
        """기수의 활성 수강생과 출석 횟수(attended_count)."""
        rows = self.conn.execute(
            "SELECT e.id AS enrollment_id, s.name, s.phone, s.persona, s.industry, "
            "(SELECT COUNT(*) FROM attendance a "
            " WHERE a.enrollment_id = e.id AND a.attended = 1) AS attended_count "
            "FROM enrollments e JOIN students s ON s.id = e.student_id "
            "WHERE e.cohort_id = ? AND e.status = 'active' ORDER BY e.id",
            (cohort_id,),
        ).fetchall()
        return [dict(r) for r in rows]
