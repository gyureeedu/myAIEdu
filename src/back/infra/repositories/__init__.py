"""저장소: 테이블 접근을 메서드로 감싼다. 업무 판단은 하지 않고 조회와 저장만 한다.

반환값은 dict(또는 None)다. API 응답 모양이 컬럼과 같아서 엔티티 클래스로 바꾸지 않는다.
"""
from .cohorts import CohortRepository
from .courses import CourseRepository
from .enrollments import EnrollmentRepository
from .students import StudentRepository
from .unit_of_work import UnitOfWork

__all__ = [
    "CohortRepository", "CourseRepository", "EnrollmentRepository",
    "StudentRepository", "UnitOfWork",
]
