import sqlite3
from contextlib import contextmanager
from pathlib import Path

from ..config import DEFAULT_DB, SCHEMA_FILE


class Database:
    def __init__(self, path=DEFAULT_DB):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        """요청마다 새 연결을 연다. 자동 커밋 모드라서 다단계 쓰기는 transaction()으로 묶는다.

        check_same_thread=False: FastAPI는 yield 의존성의 열기와 닫기, 그리고 동기 엔드포인트를
        서로 다른 스레드에서 실행할 수 있다. 연결은 요청 하나만 쓰고 공유하지 않으므로 안전하다.
        """
        conn = sqlite3.connect(self.path, isolation_level=None, timeout=10, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def init(self) -> None:
        from .seed import seed

        conn = self.connect()
        try:
            conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
            seed(conn)
        finally:
            conn.close()


@contextmanager
def transaction(conn: sqlite3.Connection):
    """BEGIN IMMEDIATE로 쓰기 잠금을 먼저 잡는다. 검사와 쓰기 사이에 다른 요청이 끼어들 수 없다."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    else:
        conn.execute("COMMIT")
