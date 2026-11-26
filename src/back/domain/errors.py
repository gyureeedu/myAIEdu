"""업무 오류. HTTP 상태 코드는 모른다. 상태 코드 변환은 api/errors.py가 맡는다."""


class DomainError(Exception):
    """모든 업무 오류의 부모. message는 사용자에게 그대로 보여 줄 한국어 문장이다."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class NotFound(DomainError):
    """대상이 없다 (404)."""


class Conflict(DomainError):
    """현재 상태와 충돌한다: 중복, 정원 초과 (409)."""


class InvalidState(DomainError):
    """지금 상태에서는 할 수 없는 동작이다: 마감된 기수, 취소된 신청 (400)."""


class DuplicateKey(Exception):
    """저장소가 고유 제약 위반을 알릴 때 쓴다. 서비스가 받아서 Conflict로 바꾼다.

    sqlite3.IntegrityError가 서비스 계층까지 새지 않게 하는 경계용 예외라서
    DomainError를 상속하지 않는다 (사용자 메시지가 없다).
    """
