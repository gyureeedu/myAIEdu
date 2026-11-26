"""7주차 예시: 경력 재료를 받아 퍼스널 브랜딩용 프롬프트 묶음을 만든다.

AI를 직접 호출하지 않는다. 수강생 환경마다 계정과 API 키 사정이 다르기 때문에,
어떤 챗봇에든 붙여 넣을 수 있는 프롬프트 텍스트를 만드는 데까지만 자동화한다.
표준 라이브러리만 쓰므로 별도 설치 없이 실행된다.

사용법:
    python branding_prompt_builder.py             # 대화형 입력
    python branding_prompt_builder.py --sample    # 예시 인물로 실행
    python branding_prompt_builder.py --out my_branding.md
"""

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# 모든 프롬프트 끝에 붙이는 공통 조건. 4050 수강생이 가장 자주 겪는 문제가
# "AI가 없는 경력을 지어냄"과 "어려운 외래어"라서 매번 명시한다.
COMMON_RULES = (
    "조건:\n"
    "- 제가 준 사실만 근거로 쓰고, 없는 경력이나 숫자를 만들어 내지 마세요.\n"
    "- 어려운 외래어 대신 쉬운 우리말을 쓰세요.\n"
    "- 과장하지 말고, 겸손하지만 자신감 있는 말투로 써 주세요."
)

# 고객 정보 보호(7주차 안전 교육): 입력에 섞이기 쉬운 연락처·이메일 형태를 찾아 경고한다.
# 완벽한 탐지는 아니며, 수강생이 스스로 다시 보게 만드는 것이 목적이다.
SENSITIVE_PATTERNS = {
    "전화번호": re.compile(r"01[016789][-\s]?\d{3,4}[-\s]?\d{4}"),
    "이메일": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "주민등록번호": re.compile(r"\d{6}[-\s]?[1-4]\d{6}"),
}


@dataclass
class CareerProfile:
    """브랜딩 프롬프트를 만드는 데 필요한 경력 재료."""

    field_and_years: str
    tasks: list[str] = field(default_factory=list)
    proudest_result: str = ""
    frequently_asked: str = ""
    target_people: str = ""


SAMPLE = CareerProfile(
    field_and_years="물류 관리 25년",
    tasks=["창고 3곳 운영", "신입 교육", "재고 시스템 교체", "거래처 납기 조율", "야간 출고 관리"],
    proudest_result="재고 오차율을 절반으로 줄임",
    frequently_asked="출고 순서 정하는 법, 물건 위치",
    target_people="창고를 처음 맡은 중소기업 관리자",
)


def find_sensitive_info(profile: CareerProfile) -> list[str]:
    """재료 안에 개인정보로 보이는 값이 있으면 그 종류 이름을 돌려준다."""
    text = " ".join([profile.field_and_years, *profile.tasks, profile.proudest_result,
                     profile.frequently_asked, profile.target_people])
    return [name for name, pattern in SENSITIVE_PATTERNS.items() if pattern.search(text)]


def _material_block(profile: CareerProfile) -> str:
    """모든 프롬프트가 공유하는 '경력 재료' 문단을 만든다."""
    return (
        f"- 분야와 햇수: {profile.field_and_years}\n"
        f"- 해 본 일: {', '.join(profile.tasks)}\n"
        f"- 가장 뿌듯한 성과: {profile.proudest_result}\n"
        f"- 동료가 자주 묻는 것: {profile.frequently_asked}\n"
        f"- 돕고 싶은 사람: {profile.target_people}"
    )


def build_prompts(profile: CareerProfile) -> list[tuple[str, str]]:
    """실습 순서(강점 → 한 줄 → 자기소개 → 채널 문구)대로 (제목, 프롬프트) 목록을 만든다."""
    material = _material_block(profile)
    return [
        ("1. 강점 3가지 뽑기",
         "당신은 20년 경력의 커리어 코치입니다.\n아래는 제 경력 재료입니다.\n\n"
         f"{material}\n\n"
         "이 재료만 근거로 저의 강점 3가지를 뽑아 주세요.\n"
         "형식: 표 (강점 이름 | 근거가 된 경험 | 이 강점이 필요한 사람)\n"
         f"{COMMON_RULES}"),
        ("2. 브랜드 한 줄 5안",
         f"아래 경력 재료를 바탕으로 저를 소개하는 한 문장을 5가지 버전으로 써 주세요.\n\n{material}\n\n"
         "형식: \"나는 [누구]가 [무엇]하도록 돕는 [나를 부르는 이름]입니다.\"\n"
         f"- 40자 이내\n{COMMON_RULES}"),
        ("3. 길이별 자기소개 3종",
         f"아래 경력 재료로 자기소개를 세 가지 길이로 써 주세요.\n\n{material}\n\n"
         "1. 30초 버전 (약 80자): 명함을 건네며 인사할 때\n"
         "2. 1분 버전 (약 250자): 모임이나 면접에서\n"
         "3. 3분 버전 (약 700자): 강의나 발표 시작할 때, 실제 경험 에피소드 1개 포함\n"
         "말하듯 자연스러운 존댓말로, 마지막 문장은 상대에게 건네는 제안으로 끝내 주세요.\n"
         f"{COMMON_RULES}"),
        ("4. 채널별 프로필 문구",
         f"아래 경력 재료로 채널별 프로필 문구를 써 주세요.\n\n{material}\n\n"
         "1. 링크드인 / 이력서 요약 (3문장, 성과 중심)\n"
         "2. 블로그·SNS 소개 (2문장, 친근하게, 이모지 1개까지)\n"
         "3. 메신저 상태 메시지 (20자 이내)\n"
         f"{COMMON_RULES}"),
    ]


def render_markdown(profile: CareerProfile) -> str:
    """프롬프트 묶음을 복사하기 쉬운 마크다운 문서로 만든다."""
    lines = ["# 나의 퍼스널 브랜딩 프롬프트 묶음", ""]
    warnings = find_sensitive_info(profile)
    if warnings:
        lines += [f"> ⚠️ 개인정보로 보이는 값이 있습니다: {', '.join(warnings)}. "
                  "챗봇에 붙여 넣기 전에 지우거나 가려 주세요.", ""]
    for title, prompt in build_prompts(profile):
        lines += [f"## {title}", "", "```", prompt, "```", ""]
    lines += ["## 결과 확인 체크리스트", "",
              "- [ ] AI가 만든 숫자와 경력이 모두 사실인가",
              "- [ ] 고객사, 동료 실명, 내부 수치를 가렸는가",
              "- [ ] 소리 내어 읽었을 때 내 말투처럼 들리는가", ""]
    return "\n".join(lines)


def _ask(question: str) -> str:
    """빈 답을 허용하지 않고 한 줄 입력을 받는다."""
    while True:
        answer = input(f"{question}\n> ").strip()
        if answer:
            return answer
        print("한 단어라도 적어 주세요.")


def ask_profile() -> CareerProfile:
    """실습 ①의 재료표 순서대로 질문해 경력 재료를 모은다."""
    print("경력 재료를 입력합니다. 고객사 이름, 연락처, 동료 실명은 적지 마세요.\n")
    return CareerProfile(
        field_and_years=_ask("일한 분야와 햇수는? (예: 물류 관리 25년)"),
        tasks=[t.strip() for t in _ask("해 본 일을 쉼표로 나눠 적어 주세요").split(",") if t.strip()],
        proudest_result=_ask("가장 뿌듯했던 성과 1가지는?"),
        frequently_asked=_ask("동료가 나에게 자주 묻는 것은?"),
        target_people=_ask("앞으로 돕고 싶은 사람은?"),
    )


def main(argv: list[str] | None = None) -> int:
    """명령행 인자를 해석해 프롬프트 묶음을 화면이나 파일로 내보낸다."""
    parser = argparse.ArgumentParser(description="퍼스널 브랜딩 프롬프트 묶음 생성기 (7주차 예시)")
    parser.add_argument("--sample", action="store_true", help="예시 인물(물류 관리 25년)로 실행")
    parser.add_argument("--out", type=Path, help="결과를 저장할 마크다운 파일 경로")
    args = parser.parse_args(argv)

    profile = SAMPLE if args.sample else ask_profile()
    document = render_markdown(profile)
    if args.out:
        args.out.write_text(document, encoding="utf-8")
        print(f"저장했습니다: {args.out}")
    else:
        print(document)
    return 0


if __name__ == "__main__":
    sys.exit(main())
