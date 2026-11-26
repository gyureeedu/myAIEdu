from typing import Optional

from ..domain.errors import Conflict, DuplicateKey, NotFound


class StudentService:
    def __init__(self, uow):
        self.uow = uow

    def create(self, data: dict) -> dict:
        try:
            student_id = self.uow.students.insert(data)
        except DuplicateKey:
            raise Conflict("이미 등록된 연락처입니다.") from None
        return self.get(student_id)

    def search(self, persona: Optional[str] = None, q: Optional[str] = None) -> list[dict]:
        return self.uow.students.search(persona, q)

    def get(self, student_id: int) -> dict:
        """수강생 정보와 신청 내역. 다른 서비스가 존재 확인용으로도 쓴다."""
        student = self.uow.students.get(student_id)
        if not student:
            raise NotFound("수강생을 찾을 수 없습니다.")
        student["enrollments"] = self.uow.enrollments.of_student(student_id)
        return student

    def update(self, student_id: int, patch: dict) -> dict:
        """None인 필드는 '바꾸지 않음'으로 본다. 값 검증은 api 스키마(StudentPatch)가 끝냈다."""
        if not self.uow.students.get(student_id):
            raise NotFound("수강생을 찾을 수 없습니다.")
        fields = {k: v for k, v in patch.items() if v is not None}
        self.uow.students.update(student_id, fields)
        return self.get(student_id)
