# 강의 자료 (docs/curriculum)

4050 직장인을 위한 생성형 AI 8주 과정의 회차별 강의록, 실습 가이드, 예시 코드를 모아 둔 곳입니다.
이 폴더는 **수업용 교재**이며 서비스 소스(`src/`)가 아닙니다. 서버나 테스트는 이 폴더를 읽지 않습니다.

## 폴더 구성

```
docs/curriculum/
  README.md                     이 파일 (목차)
  week07/                       7주차: 퍼스널 브랜딩 완성형
    lecture.md                  강사용 상세 강의록 (120분 진행안)
    practice_guide.md           수강생용 실습 가이드 (단계별 따라하기)
    examples/
      branding_prompt_builder.py    내 경력 → 브랜딩 프롬프트 묶음 생성 (표준 라이브러리만)
      profile_card.html/.css/.js    한 장짜리 프로필 카드 페이지
  week08/                       8주차: 나의 경험, AI를 만나 비즈니스가 되다
    lecture.md
    practice_guide.md
    examples/
      business_idea_canvas.py       내 경험 → 1페이지 사업 기획서 초안 + 검증 프롬프트
      landing_page.html/.css/.js    서비스 소개 1페이지(랜딩) 예시
```

## 예시 코드 실행 방법

- 파이썬 예시는 **외부 라이브러리와 API 키 없이** 동작합니다. AI를 직접 호출하지 않고,
  챗봇(ChatGPT, Claude, Gemini 등)에 붙여 넣을 프롬프트를 만들어 줍니다.
  ```
  python docs/curriculum/week07/examples/branding_prompt_builder.py --sample
  python docs/curriculum/week08/examples/business_idea_canvas.py --sample
  ```
  `--sample` 없이 실행하면 질문에 하나씩 답하는 대화형 모드가 됩니다. `--out 파일.md`로 결과를 파일에 저장할 수 있습니다.
- HTML 예시는 파일을 더블클릭해 브라우저로 열면 됩니다. 서버가 필요 없습니다.

## 서비스 커리큘럼(seed)과의 관계

`src/back/infra/seed.py`의 7·8주차 제목은 각각 "업종·업무 맞춤 활용", "안전 수칙과 업무 개선 프로젝트 발표"입니다.
이 교재는 같은 회차를 **퍼스널 브랜딩**과 **경험의 사업화**라는 주제로 심화한 버전이며,
seed의 회차별 안전 교육 주제(7주차 고객 정보 보호, 8주차 안전 수칙 총정리와 사기·딥페이크 주의)는 그대로 포함했습니다.
화면에 보이는 회차 제목까지 바꾸려면 `seed.py`를 고친 뒤 `data/edu.db`를 지우고 다시 실행해야 합니다 (아직 바꾸지 않음).
