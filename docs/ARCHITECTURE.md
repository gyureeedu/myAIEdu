# myAIEdu 아키텍처

## 1. 계층과 의존 방향

```
            ┌──────────────────────────── src/back ────────────────────────────┐
 브라우저    │                                                                   │
 src/front ─┼─► api/            HTTP <-> 서비스 변환                            │
  (fetch)   │    routers/       경로, 상태 코드만. 로직 없음                    │
            │    schemas.py     요청 검증 (규칙은 domain.rules 호출)            │
            │    deps.py        요청마다 연결 열기/닫기, 서비스 주입            │
            │    errors.py      DomainError -> {"error"} + 상태 코드            │
            │        │                                                          │
            │        ▼                                                          │
            │   services/       유스케이스 = 메서드 하나. 흐름과 트랜잭션 범위 │
            │        │          (SQL 없음, FastAPI 없음, infra import 없음)     │
            │        ▼                                                          │
            │   domain/         업무 규칙(rules.py)과 업무 오류(errors.py)      │
            │        ▲          순수 파이썬. 무엇에도 의존하지 않음             │
            │        │                                                          │
            │   infra/          SQLite. 모든 SQL은 여기에만                     │
            │    database.py    연결, transaction()                             │
            │    repositories/  테이블별 저장소 + UnitOfWork                    │
            │    schema.sql, seed.py                                            │
            │                                                                   │
            │   app.py          조립 지점: Database, 라우터, 오류 처리, 정적 파일│
            │   config.py       경로 상수                                       │
            └───────────────────────────────────────────────────────────────────┘
```

**규칙: 화살표 방향으로만 import한다.** `domain`과 `services`는 `fastapi`, `sqlite3`, `pydantic`,
`infra`, `api`를 import하지 않는다. 아래 명령의 결과가 비어 있어야 한다.

```
grep -rnE "^(from|import) .*(fastapi|sqlite3|pydantic|infra|api)" src/back/domain src/back/services
```

### 서비스가 infra를 모르는데 어떻게 DB를 쓰나 (의존성 역전)

서비스는 생성자로 `uow`를 받아 `uow.students.get(...)`, `with uow.transaction():`처럼 **쓰기만** 한다.
실제 `UnitOfWork`(infra)를 만들어 넣는 쪽은 `api/deps.py`다. 그래서 서비스 테스트에
가짜 uow를 넣을 수 있고, 나중에 DB를 바꿔도 서비스 코드는 그대로다.

## 2. 요청 하나의 흐름: `POST /api/apply`

```
routers/enrollments.apply
  └ schemas.ApplyIn 검증 ── 실패 ─► ValueError ─► 422 {"error": "연락처 형식이..."}
  └ deps.get_uow: conn 열기 ─► UnitOfWork(conn) ─► EnrollmentService(uow)
      └ EnrollmentService.apply
          with uow.transaction():            # BEGIN IMMEDIATE (쓰기 잠금)
            students.find_id_by_phone / insert
            cohorts.get                      ─ 없음 ─► NotFound ─► 404
            enrollments.find, count_active
            rules.ensure_enrollable(...)     ─ 마감/중복/정원 ─► InvalidState 400 / Conflict 409
            enrollments.insert | reactivate
                                             # 예외면 ROLLBACK, 아니면 COMMIT
  └ deps: conn.close()   (예외가 나도 실행)
```

정원 검사와 삽입이 한 잠금 안에 있어서, 마지막 한 자리에 두 요청이 동시에 와도 하나만 성공한다.
신청이 거절되면 같은 트랜잭션에서 만든 수강생도 롤백된다 (`test_apply_rejected_rolls_back_new_student`).

## 3. 오류 처리

| 계층 | 던지는 것 | HTTP |
|---|---|---|
| schemas (domain.rules의 `clean_*`, `normalize_phone`) | `ValueError` | 422 |
| services, domain.rules의 `ensure_*` | `NotFound` | 404 |
| 〃 | `Conflict` | 409 |
| 〃 | `InvalidState` | 400 |
| repositories | `DuplicateKey` (서비스가 받아 `Conflict`로 변환) | - |

상태 코드 매핑은 `api/errors.py`의 `STATUS_BY_ERROR` 한 곳에만 있다.
새 오류 종류는 `domain/errors.py`에 클래스를 만들고 이 표에 한 줄 추가한다.

## 4. 기능을 추가하는 순서 (예: 기수 생성 API)

1. **domain/rules.py**: 규칙이 있으면 순수 함수로 (예: 시작일은 오늘 이후).
2. **infra/repositories/cohorts.py**: `insert(...)` 같은 SQL 메서드.
3. **services/**: `CohortService.create(data)`. 규칙 호출, 필요하면 `with uow.transaction()`.
4. **api/schemas.py**: `CohortIn`.
5. **api/deps.py**: `get_cohort_service`.
6. **api/routers/**: 엔드포인트. 새 파일이면 `routers/__init__.py`의 `ALL_ROUTERS`에 추가.
7. **tests/**: 규칙은 `test_rules.py`, 흐름은 TestClient 테스트.

## 5. 프론트엔드 (src/front)

```
index.html        마크업만
css/style.css
js/main.js        진입점: 화면 모듈 초기화
js/api.js         fetch 래퍼와 엔드포인트 함수. 경로 문자열은 여기에만
js/util.js        $, esc (innerHTML에 넣는 서버 데이터는 반드시 esc)
js/curriculum.js  커리큘럼 아코디언
js/apply.js       기수 선택, 신청 폼
```

ES 모듈(`<script type="module">`)을 쓰므로 빌드 도구가 필요 없다.
서버는 `/`에 `index.html`을, `/assets/*`에 이 폴더를 정적으로 제공한다.

## 6. 설계 결정

- **엔티티 클래스 대신 dict.** 응답 모양이 테이블 컬럼과 거의 같아서, dataclass로 바꿨다가
  다시 dict로 돌리는 코드가 규칙보다 길어진다. 규칙이 객체 상태를 많이 다루게 되면 그때 도입한다.
- **저장소 인터페이스(Protocol) 없음.** 구현이 SQLite 하나뿐이라 덕 타이핑으로 충분하다.
  두 번째 구현(예: PostgreSQL)이 생기면 `services/ports.py`에 Protocol을 둔다.
- **`check_same_thread=False`.** FastAPI는 yield 의존성과 동기 엔드포인트를 서로 다른
  스레드에서 실행할 수 있다. 연결은 요청 하나만 쓰고 닫으므로 공유되지 않는다.
- **DB 파일은 소스 밖.** `data/edu.db`는 런타임 데이터라 루트에 둔다 (`config.DEFAULT_DB`).
- **강의 교재는 `docs/curriculum/`.** 회차별 강의록, 실습 가이드, 수강생용 예시 코드(.py, .html)는
  서비스 소스가 아니라 수업 자료라서 `src/` 밖에 둔다. 서버와 테스트는 이 폴더를 읽지 않으며,
  예시 코드는 수강생이 파일을 바로 열어 쓰도록 표준 라이브러리와 상대 경로만 쓴다.
