"""서비스 계층: 유스케이스 하나가 메서드 하나다.

- SQL을 쓰지 않는다. 저장소(uow.*)를 호출한다.
- 업무 판단은 domain.rules에 맡기고, 흐름(순서, 트랜잭션 범위)만 정한다.
- FastAPI와 infra를 import하지 않는다. uow는 생성자로 주입받는다.
"""
from .curriculum_service import CurriculumService
from .enrollment_service import EnrollmentService
from .student_service import StudentService

__all__ = ["CurriculumService", "EnrollmentService", "StudentService"]
