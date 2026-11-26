"""요청 본문 스키마. 검증 규칙 자체는 domain.rules에 있고 여기서는 연결만 한다."""
from typing import Optional

from pydantic import BaseModel, field_validator

from ..domain import rules


class StudentIn(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None
    age_group: Optional[str] = None  # '40s' | '50s'
    persona: Optional[str] = None    # 'manager' | 'owner'
    industry: Optional[str] = None

    @field_validator("name")
    @classmethod
    def check_name(cls, v):
        return rules.clean_name(v)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v):
        return rules.normalize_phone(v)

    @field_validator("age_group")
    @classmethod
    def check_age_group(cls, v):
        return rules.clean_age_group(v)

    @field_validator("persona")
    @classmethod
    def check_persona(cls, v):
        return rules.clean_persona(v)


class StudentPatch(BaseModel):
    """None인 필드는 바꾸지 않는다. 값이 오면 StudentIn과 같은 규칙으로 검증한다."""

    name: Optional[str] = None
    email: Optional[str] = None
    age_group: Optional[str] = None
    persona: Optional[str] = None
    industry: Optional[str] = None

    @field_validator("name")
    @classmethod
    def check_name(cls, v):
        return None if v is None else rules.clean_name(v)

    @field_validator("age_group")
    @classmethod
    def check_age_group(cls, v):
        return rules.clean_age_group(v)

    @field_validator("persona")
    @classmethod
    def check_persona(cls, v):
        return rules.clean_persona(v)


class EnrollIn(BaseModel):
    student_id: int
    cohort_id: int


class ApplyIn(StudentIn):
    cohort_id: int
