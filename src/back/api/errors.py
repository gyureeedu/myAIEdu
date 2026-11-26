"""업무 오류와 검증 오류를 {"error": "한국어 메시지"} JSON으로 바꾼다."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from ..domain.errors import Conflict, DomainError, InvalidState, NotFound

# 도메인 오류 종류 -> HTTP 상태 코드. 새 오류 종류를 만들면 여기에 한 줄 추가한다.
STATUS_BY_ERROR = {
    NotFound: 404,
    Conflict: 409,
    InvalidState: 400,
}


def _status_of(exc: DomainError) -> int:
    for cls in type(exc).__mro__:
        if cls in STATUS_BY_ERROR:
            return STATUS_BY_ERROR[cls]
    return 400


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def domain_error_handler(request: Request, exc: DomainError):
        return JSONResponse({"error": exc.message}, status_code=_status_of(exc))

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        msg = "입력값을 확인해 주세요."
        errs = exc.errors()
        if errs:
            raw = str(errs[0].get("msg", ""))
            # field_validator가 던진 한국어 메시지는 "Value error, ..." 형태로 온다
            if "Value error" in raw:
                msg = raw.replace("Value error, ", "")
        return JSONResponse({"error": msg}, status_code=422)
