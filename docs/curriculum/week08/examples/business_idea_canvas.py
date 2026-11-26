"""8주차 예시: 경험 재료로 '1페이지 사업 기획서' 작업 묶음을 만든다.

실습 순서(넓히기 → 좁히기 → 기획서 → 반대 검증 → 2주 실험)에 맞춘 프롬프트와,
수강생이 손으로 채울 점수표·기획서 양식을 마크다운 한 파일로 내보낸다.
7주차 예시와 같은 이유로 AI를 직접 호출하지 않으며 표준 라이브러리만 쓴다.

사용법:
    python business_idea_canvas.py             # 대화형 입력
    python business_idea_canvas.py --sample    # 예시 인물로 실행
    python business_idea_canvas.py --out my_business.md
"""

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

# 강의록 4-1절의 세 갈래. 순서가 프롬프트와 점수표에 그대로 쓰이므로 튜플로 고정한다.
BUSINESS_PATHS = ("강의·코칭", "상품·서비스(대행)", "콘텐츠·디지털 자료")

# 좁히기 기준. 동점일 때 '돈 낼 사람'을 우선하므로 맨 뒤에 두고 정렬 키에서 따로 쓴다.
CRITERIA = ("좋아하는가", "잘하는가", "돈 낼 사람이 있는가")

# 실험은 '작아야' 의미가 있다. 강의에서 정한 상한을 프롬프트에 그대로 박아 넣는다.
EXPERIMENT_DAYS = 14
EXPERIMENT_BUDGET_WON = 100_000


@dataclass
class Experience:
    """사업 아이디어를 만드는 데 쓰는 경험 재료. 7주차 결과물을 그대로 이어 받는다."""

    brand_line: str
    career: str
    proudest_result: str


@dataclass
class IdeaScore:
    """수강생이 매긴 아이디어 점수 (각 1~5점)."""

    idea: str
    like: int
    good_at: int
    will_pay: int

    @property
    def total(self) -> int:
        return self.like + self.good_at + self.will_pay


SAMPLE = Experience(
    brand_line="창고를 처음 맡은 관리자가 재고 실수 없이 출고하도록 돕는 25년 차 물류 현장 코치",
    career="물류 관리 25년. 창고 3곳 운영, 신입 교육, 재고 시스템 교체, 거래처 납기 조율",
    proudest_result="재고 오차율을 절반으로 줄임",
)

SAMPLE_SCORES = [
    IdeaScore("중소기업 창고 관리자 1:1 코칭 (4주)", like=5, good_at=5, will_pay=3),
    IdeaScore("소규모 쇼핑몰 재고 정리 대행", like=3, good_at=4, will_pay=4),
    IdeaScore("창고 출고 순서표 템플릿 + 안내서", like=4, good_at=4, will_pay=4),
]


def score_error(score: IdeaScore) -> str | None:
    """점수가 1~5 범위를 벗어나면 한국어 오류 문장을, 정상이면 None을 돌려준다."""
    for name, value in zip(CRITERIA, (score.like, score.good_at, score.will_pay)):
        if not 1 <= value <= 5:
            return f"'{score.idea}'의 '{name}' 점수는 1~5 사이여야 합니다 (입력값: {value})."
    return None


def pick_best(scores: list[IdeaScore]) -> IdeaScore:
    """합계가 가장 높은 아이디어를 고른다. 동점이면 '돈 낼 사람' 점수가 높은 쪽을 고른다."""
    if not scores:
        raise ValueError("점수를 매긴 아이디어가 하나 이상 있어야 합니다.")
    return max(scores, key=lambda s: (s.total, s.will_pay))


def build_prompts(exp: Experience, chosen_idea: str) -> list[tuple[str, str]]:
    """실습 가이드 1·3·4·5단계 프롬프트를 (제목, 본문) 목록으로 만든다."""
    paths = "  ".join(f"{i}. {p}" for i, p in enumerate(BUSINESS_PATHS, start=1))
    return [
        ("1단계. 아이디어 넓히기",
         "당신은 중장년 창업을 돕는 비즈니스 코치입니다.\n"
         f"제 브랜드 한 줄은 \"{exp.brand_line}\"입니다.\n"
         f"제 경력: {exp.career}. 가장 뿌듯한 성과: {exp.proudest_result}\n\n"
         "이 경험으로 시작할 수 있는 작은 사업 아이디어를 아래 세 갈래에서 각각 3개씩, 총 9개 제안해 주세요.\n"
         f"{paths}\n"
         "형식: 표 (갈래 | 아이디어 | 고객 | 시작 비용 대략 | 첫 달에 해 볼 일)\n"
         "조건: 큰 투자 없이 혼자 시작할 수 있는 것만, 제가 준 경력에 없는 능력을 전제하지 말 것"),
        ("3단계. 1페이지 기획서 초안",
         f"제가 고른 아이디어는 \"{chosen_idea}\"입니다.\n"
         "1페이지 사업 기획서를 아래 6칸으로 써 주세요.\n\n"
         "1. 고객: 누구인가 (나이대, 상황)\n"
         "2. 문제: 그 고객이 실제로 하는 말투로 2~3문장\n"
         "3. 해결책: 내가 제공하는 것\n"
         f"4. 왜 나인가: {exp.career}, {exp.proudest_result}\n"
         "5. 가격과 방식: 1회 / 패키지 / 월 구독 중 2가지 안과 가격 범위\n"
         f"6. 가장 작은 실험: {EXPERIMENT_DAYS}일 안에, {EXPERIMENT_BUDGET_WON:,}원 이하로 "
         "실제 고객 반응을 확인하는 방법 2가지\n\n"
         "조건: 시장 규모나 통계 숫자는 쓰지 말고, 필요한 곳은 \"확인 필요\"라고 표시"),
        ("4단계. AI를 반대편에 세우기",
         "이제 당신은 이 사업에 돈을 낼지 고민하는 깐깐한 고객이자, 냉정한 투자자입니다.\n"
         "위 기획서에서 가장 약한 부분 3가지를 날카로운 질문으로 해 주세요.\n"
         "칭찬은 빼고 약점만 말해 주세요."),
        (f"5단계. {EXPERIMENT_DAYS}일 실험 계획",
         f"위 기획서와 질문을 바탕으로, {EXPERIMENT_DAYS}일 동안 해 볼 가장 작은 실험 1개를 설계해 주세요.\n"
         "형식:\n"
         "- 실험 이름\n"
         "- 확인하려는 가설 한 문장 (\"[고객]은 [해결책]에 [가격]을 낼 것이다\")\n"
         f"- 날짜별 할 일 (1일차~{EXPERIMENT_DAYS}일차, 하루 30분 이내)\n"
         "- 성공 기준 (숫자 하나, 예: 사전 신청 5명)\n"
         "- 실패해도 얻는 것"),
    ]


def _score_table(scores: list[IdeaScore]) -> list[str]:
    """2단계 좁히기 점수표를 마크다운 표 줄 목록으로 만든다."""
    header = "| 아이디어 | " + " | ".join(CRITERIA) + " | 합계 |"
    divider = "|---" * (len(CRITERIA) + 2) + "|"
    rows = [f"| {s.idea} | {s.like} | {s.good_at} | {s.will_pay} | {s.total} |" for s in scores]
    return [header, divider, *rows]


def render_markdown(exp: Experience, scores: list[IdeaScore]) -> str:
    """점수표, 선택 결과, 프롬프트, 기획서 빈 양식을 하나의 마크다운 문서로 묶는다."""
    best = pick_best(scores)
    (widen_title, widen_prompt), *later_prompts = build_prompts(exp, best.idea)
    # 실습 순서대로 읽히도록 1단계 프롬프트 → 2단계 점수표 → 3~5단계 프롬프트 순으로 배치한다.
    lines = ["# 나의 경험 사업화 작업지", "",
             f"**브랜드 한 줄**: {exp.brand_line}", "",
             f"## {widen_title}", "", "```", widen_prompt, "```", "",
             "## 2단계. 좁히기 점수표", "", *_score_table(scores), "",
             f"→ 선택한 아이디어: **{best.idea}** (합계 {best.total}점)", ""]
    for title, prompt in later_prompts:
        lines += [f"## {title}", "", "```", prompt, "```", ""]
    lines += ["## 1페이지 기획서 (AI 초안을 보고 내 말로 다시 채우기)", "",
              "| 칸 | 내용 |", "|---|---|",
              "| 고객 | |", "| 문제 | |", "| 해결책 | |",
              f"| 왜 나인가 | {exp.proudest_result} |",
              "| 가격과 방식 | |", "| 가장 작은 실험 | |", "",
              "> AI가 제시한 시장 규모·통계는 원문 자료로 확인하기 전에는 쓰지 않습니다.", ""]
    return "\n".join(lines)


def _ask(question: str) -> str:
    """빈 답을 허용하지 않고 한 줄 입력을 받는다."""
    while True:
        answer = input(f"{question}\n> ").strip()
        if answer:
            return answer
        print("한 단어라도 적어 주세요.")


def _ask_score(idea: str, criterion: str) -> int:
    """1~5 사이 정수가 들어올 때까지 점수를 다시 묻는다."""
    while True:
        raw = _ask(f"  '{idea}' - {criterion}? (1~5)")
        if raw.isdigit() and 1 <= int(raw) <= 5:
            return int(raw)
        print("1에서 5 사이 숫자로 적어 주세요.")


def ask_inputs() -> tuple[Experience, list[IdeaScore]]:
    """경험 재료와, 챗봇에서 받은 아이디어 중 마음에 드는 3개의 점수를 묻는다."""
    print("7주차 결과물을 옆에 두고 답해 주세요. 고객 실명이나 내부 수치는 적지 마세요.\n")
    exp = Experience(
        brand_line=_ask("브랜드 한 줄은?"),
        career=_ask("경력 요약은? (분야와 햇수, 해 본 일)"),
        proudest_result=_ask("가장 뿌듯한 성과는?"),
    )
    print("\n챗봇의 1단계 답에서 마음에 드는 아이디어 3개를 골라 점수를 매깁니다.")
    scores = []
    for n in range(1, 4):
        idea = _ask(f"아이디어 {n}")
        like, good_at, will_pay = (_ask_score(idea, c) for c in CRITERIA)
        scores.append(IdeaScore(idea, like, good_at, will_pay))
    return exp, scores


def main(argv: list[str] | None = None) -> int:
    """명령행 인자를 해석해 작업지를 화면이나 파일로 내보낸다."""
    parser = argparse.ArgumentParser(description="경험 사업화 작업지 생성기 (8주차 예시)")
    parser.add_argument("--sample", action="store_true", help="예시 인물(물류 관리 25년)로 실행")
    parser.add_argument("--out", type=Path, help="결과를 저장할 마크다운 파일 경로")
    args = parser.parse_args(argv)

    exp, scores = (SAMPLE, SAMPLE_SCORES) if args.sample else ask_inputs()
    errors = [msg for msg in map(score_error, scores) if msg]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    document = render_markdown(exp, scores)
    if args.out:
        args.out.write_text(document, encoding="utf-8")
        print(f"저장했습니다: {args.out}")
    else:
        print(document)
    return 0


if __name__ == "__main__":
    sys.exit(main())
