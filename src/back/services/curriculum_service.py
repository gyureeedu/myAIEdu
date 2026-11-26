from ..domain import rules
from ..domain.errors import NotFound


class CurriculumService:
    def __init__(self, uow):
        self.uow = uow

    def get_curriculum(self) -> dict:
        course = self.uow.courses.first_course()
        if not course:
            raise NotFound("등록된 과정이 없습니다.")
        return {"course": course, "lessons": self.uow.courses.lessons_of(course["id"])}

    def get_lesson(self, week_no: int) -> dict:
        lesson = self.uow.courses.lesson_by_week(week_no)
        if not lesson:
            raise NotFound(f"{week_no}주차 커리큘럼이 없습니다.")
        lesson.pop("id")  # 내부 키는 응답에 싣지 않는다
        return lesson

    def list_cohorts(self, only_open: bool = True) -> list[dict]:
        cohorts = self.uow.cohorts.list_with_enrolled(only_open)
        for c in cohorts:
            c["remaining"] = rules.remaining_seats(c["capacity"], c["enrolled"])
        return cohorts
