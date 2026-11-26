from typing import Optional


class CohortRepository:
    """기수(cohorts)."""

    def __init__(self, conn):
        self.conn = conn

    def get(self, cohort_id: int) -> Optional[dict]:
        row = self.conn.execute("SELECT * FROM cohorts WHERE id = ?", (cohort_id,)).fetchone()
        return dict(row) if row else None

    def list_with_enrolled(self, only_open: bool = True) -> list[dict]:
        """기수마다 현재 활성 신청 수(enrolled)를 함께 돌려준다."""
        sql = (
            "SELECT c.id, c.name, c.start_date, c.capacity, c.status, "
            "(SELECT COUNT(*) FROM enrollments e "
            " WHERE e.cohort_id = c.id AND e.status = 'active') AS enrolled "
            "FROM cohorts c "
        )
        if only_open:
            sql += "WHERE c.status = 'open' "
        sql += "ORDER BY c.start_date"
        return [dict(r) for r in self.conn.execute(sql).fetchall()]
