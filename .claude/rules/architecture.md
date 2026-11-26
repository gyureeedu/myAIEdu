# 아키텍처 규칙 (myAIEdu)

이 규칙은 `src/back`과 `src/front` 구조를 지키기 위한 것이다. 코드를 쓰거나 고칠 때 항상 따른다.
자세한 설계 배경과 요청 흐름은 `docs/ARCHITECTURE.md`를 본다.

## 1. 폴더 구조 (고정)

```
main.py              실행 진입점. 여기에 로직을 두지 않는다.
src/back/            백엔드 전부
  app.py             앱 조립 지점. 계층을 연결하는 코드는 여기에만 둔다
  config.py          경로 상수
  api/               HTTP 계층
    routers/         엔드포인트 정의
    schemas.py       요청 본문 스키마
    deps.py          의존성 주입
    errors.py        오류 → HTTP 응답 변환
  services/          유스케이스
  domain/            업무 규칙과 업무 오류
  infra/             SQLite, SQL, 저장소, 트랜잭션, 시드
src/front/           프론트엔드 전부
  index.html         마크업만
  css/               스타일
  js/                화면 모듈 (ES 모듈)
data/                런타임 데이터 (소스 아님, 커밋 대상 아님)
tests/               테스트
docs/                설계 문서
```

- 위 목록에 없는 최상위 폴더나 `src/back`, `src/front` 바로 아래 새 폴더는 만들지 않는다.
  꼭 필요하면 먼저 사용자에게 묻고, 승인 후 `docs/ARCHITECTURE.md`도 함께 고친다.
- 새 파일은 위 구조에서 역할에 맞는 폴더에만 둔다. 애매하면 "어느 계층의 책임인가"를 먼저 정한다.

## 2. 계층 의존 방향 (가장 중요)

```
api  →  services  →  domain  ←  infra
```

| 계층 | import해도 되는 것 | import하면 안 되는 것 |
|---|---|---|
| `domain` | 표준 라이브러리 (`re`, `typing` 등) | `fastapi`, `pydantic`, `sqlite3`, `services`, `infra`, `api` |
| `services` | `domain`, 같은 `services` 안의 다른 서비스 | `fastapi`, `sqlite3`, `pydantic`, `infra`, `api` |
| `infra` | `domain`, 표준 라이브러리 | `fastapi`, `services`, `api` |
| `api` | 모든 계층 | (라우터에 업무 로직을 넣지 않는다) |
| `app.py` | 모든 계층 | (다른 계층이 `app.py`를 import하지 않는다) |

**검사 명령 (커밋 전 실행, 결과가 비어 있어야 한다):**

```
grep -rnE "^(from|import) .*(fastapi|sqlite3|pydantic|infra|api)" src/back/domain src/back/services
```

## 3. 계층별 책임

### 라우터 (`api/routers/`)
- 경로, HTTP 메서드, 상태 코드, `Depends`만 적는다.
- 본문은 서비스 메서드 한 줄 호출이 기본이다. `if`, 반복문, SQL, 트랜잭션을 넣지 않는다.
- 라우터는 `Depends(get_xxx_service)`로 서비스를 받는다. `request.app.state.db`를 직접 만지지 않는다.

### 스키마 (`api/schemas.py`)
- 입력 형식 검증은 `pydantic`으로 한다. 실제 규칙 함수는 `domain/rules.py`에 두고 여기서 호출만 한다.
- 검증 실패는 `ValueError`로 던지고 한국어 메시지를 쓴다. 그래야 422 응답에 그대로 실린다.

### 서비스 (`services/`)
- 유스케이스 하나가 메서드 하나다. 생성자에서 `uow`를 받는다.
- SQL을 쓰지 않는다. `uow.<저장소>.<메서드>()`만 호출한다.
- 업무 판단은 `domain.rules`의 함수를 부른다. 서비스 안에 `if` 규칙을 새로 쓰지 않는다.
- 여러 번 쓰는 작업은 `with self.uow.transaction():` 안에서 한다.
- 없는 대상은 `NotFound`, 상태 충돌은 `Conflict`, 지금 할 수 없는 동작은 `InvalidState`를 던진다.
- `sqlite3`나 `HTTPException`을 잡지 않는다. 저장소가 `DuplicateKey`로 알려 주면 그때 `Conflict`로 바꾼다.

### 도메인 (`domain/`)
- 순수 함수와 예외만 둔다. DB나 요청 객체를 받지 않는다.
- 업무 오류는 `DomainError`를 상속한다. 메시지는 사용자에게 보이는 한국어 문장이다.
- 상태 코드 번호(404 등)를 여기에 적지 않는다. 매핑은 `api/errors.py`의 `STATUS_BY_ERROR`에만 있다.
- 새 규칙은 먼저 `tests/test_rules.py`에 테스트를 쓴다. DB 없이 돌아야 한다.

### 인프라 (`infra/`)
- SQL 문자열은 `infra/repositories/` 안에만 있다. 서비스, 라우터, 도메인에 SQL이 보이면 잘못이다.
- 저장소는 조회와 저장만 한다. 정원 검사나 마감 검사 같은 판단을 넣지 않는다.
- 저장소는 `dict` 또는 `None`을 반환한다. 엔티티 클래스는 새로 만들지 않는다 (이유는 `docs/ARCHITECTURE.md` 6절).
- 사용자 입력을 SQL에 넣을 때는 항상 `?` 바인딩을 쓴다. f-string으로 값을 넣지 않는다.
  예외로 컬럼 이름은 `UPDATABLE_COLUMNS`처럼 허용 목록을 거친 것만 넣는다.
- 다단계 쓰기는 `transaction(conn)`(또는 `uow.transaction()`)으로 감싼다. `BEGIN IMMEDIATE`로 시작한다.
- 연결을 직접 `connect()` 하는 곳은 `api/deps.py`뿐이다.

## 4. 트랜잭션 규칙

- 정원 확인과 신청 삽입은 반드시 같은 트랜잭션 안에 둔다. 밖에서 확인하고 안에서 넣으면 동시 요청에 정원이 넘는다.
- 여러 저장소를 거치는 쓰기는 `uow`를 하나만 쓴다. 저장소마다 연결을 따로 열지 않는다.
- 트랜잭션 안에서 `commit`/`rollback`을 직접 호출하지 않는다. `transaction()`이 맡는다.
- 트랜잭션 안에서 정의한 `ApiError`성 예외는 그대로 위로 던져 롤백시킨다. 삼키지 않는다.

## 5. 오류 처리

| 상황 | 던지는 것 | 결과 |
|---|---|---|
| 입력 형식이 틀림 | `ValueError` (pydantic 검증 안) | 422 |
| 대상 없음 | `NotFound` | 404 |
| 중복, 정원 초과 | `Conflict` | 409 |
| 마감, 취소 상태에서 불가 | `InvalidState` | 400 |
| 그 밖의 예상 못 한 오류 | 잡지 않는다 | 500 (FastAPI 기본) |

- 응답 본문은 항상 `{"error": "한국어 메시지"}` 형식이다.
- 새 오류 종류를 만들면 `domain/errors.py`에 클래스를 추가하고 `api/errors.py`의 `STATUS_BY_ERROR`에 한 줄 추가한다.

## 6. 프론트엔드 (`src/front/`)

- 서버 호출은 `js/api.js`에만 있다. 화면 모듈에서 `fetch`를 직접 부르지 않는다.
- 경로 문자열(`"/api/..."`)도 `api.js`에만 둔다.
- `innerHTML`에 서버 데이터를 넣을 때는 반드시 `esc()`를 거친다 (`js/util.js`).
- 공통 도우미(`$`, `esc`)는 `util.js`에만 정의한다. 화면 모듈마다 다시 만들지 않는다.
- 화면 모듈(`curriculum.js`, `apply.js` 등)은 한 화면의 로직만 담는다. 두 화면이 같은 코드를 쓰면 `util.js`나 `api.js`로 올린다.
- `main.js`는 초기화 호출만 한다. 로직을 두지 않는다.
- 빌드 도구와 외부 라이브러리는 추가하지 않는다. 필요하면 먼저 묻는다.
- HTML에 인라인 `<script>`나 `<style>`을 쓰지 않는다. 각각 `js/`, `css/`에 둔다.
- 정적 경로는 항상 `/assets/...`를 쓴다.

## 7. 테스트

- 업무 규칙은 `tests/test_rules.py`에서 DB 없이 검사한다.
- API 흐름은 `tests/test_enrollment_flow.py`에서 `TestClient`와 임시 DB로 검사한다.
- 테스트는 `data/edu.db`를 건드리지 않는다. 항상 `tempfile`의 임시 경로를 쓴다.
- 기능을 바꾸면 테스트를 먼저 고치거나 추가하고, 전체를 돌린다:
  `python -m unittest discover -s tests -v`
- 테스트가 실패하면 원인을 고칠 때까지 작업을 끝냈다고 보고하지 않는다.

## 8. 코드 작성 기본

- 한국어 주석과 사용자 메시지를 쓴다. 코드 식별자는 영어 `snake_case`(파이썬), `camelCase`(JS)다.
- 함수는 한 가지 일만 한다. 서비스 메서드가 길어지면 `_private` 헬퍼로 나눈다.
- 주석은 "무엇"이 아니라 "왜"만 쓴다. 자명한 주석은 달지 않는다.
- 미사용 import, 죽은 코드, 주석 처리된 코드를 남기지 않는다.
- 의존성을 새로 추가할 때는 `requirements.txt`에 적고 이유를 사용자에게 알린다.

## 9. 변경 체크리스트

새 기능이나 수정을 끝내기 전에 다음을 확인한다.

1. 코드가 올바른 계층 폴더에 있는가 (섹션 1, 3)
2. 의존 방향 검사 명령 결과가 비어 있는가 (섹션 2)
3. SQL이 `infra/repositories/` 밖에 없는가 (섹션 3)
4. 여러 단계 쓰기가 `transaction()`으로 묶였는가 (섹션 4)
5. 새 오류 종류가 `STATUS_BY_ERROR`에 등록되었는가 (섹션 5)
6. `innerHTML`의 서버 데이터가 `esc()`를 거치는가 (섹션 6)
7. 전체 테스트가 통과하는가 (섹션 7)
8. 구조가 바뀌었다면 `docs/ARCHITECTURE.md`와 `README.md`의 폴더 구조를 고쳤는가

## 10. 예외

- 규칙을 어겨야 하는 이유가 있으면 코드에 짧은 주석으로 이유를 남기고, 사용자에게 먼저 알린다.
- 이 규칙과 `docs/ARCHITECTURE.md`가 다르면 규칙이 우선이다. 문서를 규칙에 맞춘다.
