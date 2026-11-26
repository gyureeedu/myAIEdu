"""순수 업무 규칙. DB 없이 단위 테스트할 수 있다.

입력값 검증 함수(normalize_phone, clean_*)는 ValueError를 던진다.
Pydantic field_validator 안에서 호출되어 422 응답이 되기 때문이다.
상태 검사 함수(ensure_*)는 DomainError를 던진다.
"""
import re
from typing import Optional

from .errors import Conflict, InvalidState

AGE_GROUPS = ("40s", "50s")
PERSONAS = ("manager", "owner")

_PHONE_RE = re.compile(r"^01[0-9]-?\d{3,4}-?\d{4}$")


# ---- 입력값 규칙 ---------------------------------------------------------

def normalize_phone(value: str) -> str:
    """휴대폰 번호를 010-1234-5678 형태로 통일한다. 표기가 달라도 같은 번호로 본다."""
    digits = re.sub(r"\D", "", value)
    if not _PHONE_RE.match(value.strip()) and not re.match(r"^01\d{8,9}$", digits):
        raise ValueError("연락처 형식이 올바르지 않습니다. 예: 010-1234-5678")
    if len(digits) == 11:
        return f"{digits[:3]}-{digits[3:7]}-{digits[7:]}"
    return f"{digits[:3]}-{digits[3:6]}-{digits[6:]}"


def clean_name(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("이름을 입력해 주세요.")
    return value


def clean_age_group(value: Optional[str]) -> Optional[str]:
    if value not in (None, "", *AGE_GROUPS):
        raise ValueError("연령대는 40s 또는 50s 여야 합니다.")
    return value or None


def clean_persona(value: Optional[str]) -> Optional[str]:
    if value not in (None, "", *PERSONAS):
        raise ValueError("유형은 manager 또는 owner 여야 합니다.")
    return value or None


# ---- 수강 신청 규칙 ------------------------------------------------------

def ensure_enrollable(cohort_status: str, already_active: bool, enrolled: int, capacity: int) -> None:
    """기수에 새로 신청할 수 있는지 검사한다. 검사 순서가 곧 오류 우선순위다."""
    if cohort_status != "open":
        raise InvalidState("모집이 마감된 기수입니다.")
    if already_active:
        raise Conflict("이미 신청한 기수입니다.")
    if enrolled >= capacity:
        raise Conflict("정원이 모두 찼습니다.")


def ensure_attendance_recordable(enrollment_status: str) -> None:
    if enrollment_status != "active":
        raise InvalidState("취소된 신청은 출석을 기록할 수 없습니다.")


def remaining_seats(capacity: int, enrolled: int) -> int:
    return max(capacity - enrolled, 0)


def attendance_rate(attended: int, total_lessons: int) -> int:
    """출석률(%)을 반올림한 정수. 회차가 0개여도 0으로 나누지 않는다."""
    return round(attended / (total_lessons or 1) * 100)
