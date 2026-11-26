from ..database import transaction
from .cohorts import CohortRepository
from .courses import CourseRepository
from .enrollments import EnrollmentRepository
from .students import StudentRepository


class UnitOfWork:
    """요청 하나가 쓰는 연결 하나와, 그 연결을 공유하는 저장소 묶음.

    모든 저장소가 같은 연결을 쓰므로 `with uow.transaction():` 안의 작업은
    저장소를 여러 개 거쳐도 한 트랜잭션으로 커밋되거나 함께 롤백된다.
    서비스는 이 클래스를 import하지 않고 받은 객체를 그대로 쓴다 (의존성 역전).
    """

    def __init__(self, conn):
        self.conn = conn
        self.courses = CourseRepository(conn)
        self.cohorts = CohortRepository(conn)
        self.students = StudentRepository(conn)
        self.enrollments = EnrollmentRepository(conn)

    def transaction(self):
        return transaction(self.conn)
