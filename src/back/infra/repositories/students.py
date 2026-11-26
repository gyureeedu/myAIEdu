import sqlite3
from typing import Optional

from ...domain.errors import DuplicateKey

# UPDATE 문에 컬럼 이름이 그대로 들어가므로, 허용 목록 밖의 키는 절대 받지 않는다.
UPDATABLE_COLUMNS = frozenset({"name", "email", "age_group", "persona", "industry"})


class StudentRepository:
    """수강생(students)."""

    def __init__(self, conn):
        self.conn = conn

    def get(self, student_id: int) -> Optional[dict]:
        row = self.conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        return dict(row) if row else None

    def find_id_by_phone(self, phone: str) -> Optional[int]:
        row = self.conn.execute("SELECT id FROM students WHERE phone = ?", (phone,)).fetchone()
        return row["id"] if row else None

    def insert(self, data: dict) -> int:
        """새 수강생 id를 돌려준다. 연락처가 이미 있으면 DuplicateKey."""
        try:
            return self.conn.execute(
                "INSERT INTO students (name, phone, email, age_group, persona, industry) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (data["name"], data["phone"], data.get("email"), data.get("age_group"),
                 data.get("persona"), data.get("industry")),
            ).lastrowid
        except sqlite3.IntegrityError as e:
            raise DuplicateKey("students.phone") from e

    def search(self, persona: Optional[str] = None, q: Optional[str] = None) -> list[dict]:
        sql, args = "SELECT * FROM students WHERE 1=1", []
        if persona:
            sql += " AND persona = ?"
            args.append(persona)
        if q:
            sql += " AND (name LIKE ? OR phone LIKE ?)"
            args += [f"%{q}%", f"%{q}%"]
        return [dict(r) for r in self.conn.execute(sql + " ORDER BY id DESC", args).fetchall()]

    def update(self, student_id: int, fields: dict) -> None:
        bad = set(fields) - UPDATABLE_COLUMNS
        if bad:
            raise ValueError(f"수정할 수 없는 컬럼: {sorted(bad)}")
        if not fields:
            return
        sets = ", ".join(f"{k} = ?" for k in fields)
        self.conn.execute(
            f"UPDATE students SET {sets} WHERE id = ?", (*fields.values(), student_id)
        )
