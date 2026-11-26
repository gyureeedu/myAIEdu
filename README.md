# myAIEdu

4050 AI 업무 실습 8주 과정의 커리큘럼 조회와 수강 신청 서비스 (FastAPI + SQLite + 바닐라 JS).

## 실행

```
pip install -r requirements.txt
python main.py            # http://127.0.0.1:8000  (--port, --host 선택)
```

첫 실행 때 `data/edu.db`가 만들어지고 8주 커리큘럼과 샘플 기수 2개가 자동으로 들어갑니다.
API 문서는 `http://127.0.0.1:8000/docs`.

## 폴더 구조

```
main.py          실행 진입점 (src를 import 경로에 추가)
src/back/        백엔드: api → services → domain ← infra
src/front/       화면: index.html, css/, js/ (ES 모듈)
data/edu.db      런타임 DB (소스 아님)
tests/           unittest
docs/ARCHITECTURE.md   계층 규칙, 요청 흐름, 기능 추가 순서
docs/curriculum/       회차별 강의록, 실습 가이드, 예시 코드 (수업 교재, 서비스 소스 아님)
```

## 테스트

```
python -m unittest discover -s tests -v
```

임시 DB를 쓰므로 `data/edu.db`를 건드리지 않습니다. `test_rules.py`는 DB 없이 업무 규칙만 검사합니다.

## 데이터 수정

- 커리큘럼과 안전 교육 주제: `src/back/infra/seed.py` 수정 후 `data/edu.db` 삭제하고 재실행
- 샘플 기수의 정원과 이름: 같은 파일의 `seed()`
- 업무 규칙(정원, 연락처 형식, 출석률): `src/back/domain/rules.py`

## 주요 API

| 메서드 | 경로 | 설명 |
|---|---|---|
| GET | `/api/curriculum` | 과정과 8주 회차 |
| GET | `/api/cohorts` | 모집 중인 기수와 남은 자리 |
| POST | `/api/apply` | 웹 신청 폼용 (수강생 등록 + 기수 신청을 한 트랜잭션으로) |
| POST/GET/PATCH | `/api/students` | 수강생 관리 |
| POST/DELETE | `/api/enrollments` | 신청, 취소 |
| PUT | `/api/enrollments/{id}/attendance/{week}` | 출석 |
| GET | `/api/cohorts/{id}/roster` | 기수 명단과 출석률 |

오류 응답은 `{"error": "한국어 메시지"}` 형식입니다.
