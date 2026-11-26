"""라우터: 경로와 상태 코드만 정하고 바로 서비스를 호출한다. 로직을 두지 않는다."""
from . import curriculum, enrollments, students

ALL_ROUTERS = [curriculum.router, students.router, enrollments.router]
