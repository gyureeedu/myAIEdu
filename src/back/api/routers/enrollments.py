from fastapi import APIRouter, Depends

from ...services import EnrollmentService
from ..deps import get_enrollment_service
from ..schemas import ApplyIn, EnrollIn

router = APIRouter(prefix="/api", tags=["enrollments"])


@router.post("/apply", status_code=201)
def apply(body: ApplyIn, svc: EnrollmentService = Depends(get_enrollment_service)):
    """웹 신청 폼: 수강생 등록과 기수 신청을 한 번에 처리한다."""
    return svc.apply(body.model_dump())


@router.post("/enrollments", status_code=201)
def enroll(body: EnrollIn, svc: EnrollmentService = Depends(get_enrollment_service)):
    return svc.enroll(body.student_id, body.cohort_id)


@router.delete("/enrollments/{enrollment_id}")
def cancel(enrollment_id: int, svc: EnrollmentService = Depends(get_enrollment_service)):
    return svc.cancel(enrollment_id)


@router.put("/enrollments/{enrollment_id}/attendance/{week_no}")
def attendance(enrollment_id: int, week_no: int, attended: bool = True,
               svc: EnrollmentService = Depends(get_enrollment_service)):
    return svc.set_attendance(enrollment_id, week_no, attended)


@router.get("/cohorts/{cohort_id}/roster")
def roster(cohort_id: int, svc: EnrollmentService = Depends(get_enrollment_service)):
    return svc.roster(cohort_id)
