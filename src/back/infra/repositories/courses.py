from typing import Optional

_LESSON_COLS = "week_no, stage, title, practice, safety_topic"


class CourseRepository:
    """과정(courses)과 회차(lessons)."""

    def __init__(self, conn):
        self.conn = conn

    def first_course(self) -> Optional[dict]:
        row = self.conn.execute("SELECT * FROM courses ORDER BY id LIMIT 1").fetchone()
        return dict(row) if row else None

    def lessons_of(self, course_id: int) -> list[dict]:
        rows = self.conn.execute(
            f"SELECT {_LESSON_COLS} FROM lessons WHERE course_id = ? ORDER BY week_no",
            (course_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def lesson_by_week(self, week_no: int) -> Optional[dict]:
        row = self.conn.execute(
            f"SELECT id, {_LESSON_COLS} FROM lessons WHERE week_no = ?", (week_no,)
        ).fetchone()
        return dict(row) if row else None

    def count_lessons(self) -> int:
        return self.conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
