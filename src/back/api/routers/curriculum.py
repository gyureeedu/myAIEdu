from fastapi import APIRouter, Depends

from ...services import CurriculumService
from ..deps import get_curriculum_service

router = APIRouter(prefix="/api", tags=["curriculum"])


@router.get("/curriculum")
def curriculum(svc: CurriculumService = Depends(get_curriculum_service)):
    return svc.get_curriculum()


@router.get("/curriculum/{week_no}")
def lesson(week_no: int, svc: CurriculumService = Depends(get_curriculum_service)):
    return svc.get_lesson(week_no)


@router.get("/cohorts")
def cohorts(svc: CurriculumService = Depends(get_curriculum_service)):
    return svc.list_cohorts()
