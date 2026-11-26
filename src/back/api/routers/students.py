from typing import Optional

from fastapi import APIRouter, Depends

from ...services import StudentService
from ..deps import get_student_service
from ..schemas import StudentIn, StudentPatch

router = APIRouter(prefix="/api/students", tags=["students"])


@router.post("", status_code=201)
def create(body: StudentIn, svc: StudentService = Depends(get_student_service)):
    return svc.create(body.model_dump())


@router.get("")
def list_(persona: Optional[str] = None, q: Optional[str] = None,
          svc: StudentService = Depends(get_student_service)):
    return svc.search(persona, q)


@router.get("/{student_id}")
def detail(student_id: int, svc: StudentService = Depends(get_student_service)):
    return svc.get(student_id)


@router.patch("/{student_id}")
def patch(student_id: int, body: StudentPatch,
          svc: StudentService = Depends(get_student_service)):
    return svc.update(student_id, body.model_dump())
