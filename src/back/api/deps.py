"""FastAPI 의존성 주입. 요청마다 연결 하나를 열고, 응답 후 반드시 닫는다."""
from fastapi import Depends, Request

from ..infra.repositories import UnitOfWork
from ..services import CurriculumService, EnrollmentService, StudentService


def get_uow(request: Request):
    conn = request.app.state.db.connect()
    try:
        yield UnitOfWork(conn)
    finally:
        conn.close()


def get_curriculum_service(uow: UnitOfWork = Depends(get_uow)) -> CurriculumService:
    return CurriculumService(uow)


def get_student_service(uow: UnitOfWork = Depends(get_uow)) -> StudentService:
    return StudentService(uow)


def get_enrollment_service(uow: UnitOfWork = Depends(get_uow)) -> EnrollmentService:
    return EnrollmentService(uow)
