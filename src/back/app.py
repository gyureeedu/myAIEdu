"""조립 지점(composition root). 계층을 연결하는 코드는 이 파일에만 둔다."""
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .api.errors import register_error_handlers
from .api.routers import ALL_ROUTERS
from .config import DEFAULT_DB, FRONT_DIR
from .infra.database import Database


def create_app(db_path=DEFAULT_DB) -> FastAPI:
    """앱 팩토리. 테스트는 임시 db_path를 넘겨 호출한다."""
    app = FastAPI(title="4050 AI 교육")

    db = Database(db_path)
    db.init()
    app.state.db = db

    register_error_handlers(app)
    for router in ALL_ROUTERS:
        app.include_router(router)

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(FRONT_DIR / "index.html")

    # 프론트 정적 파일(css, js). /api 라우트를 가리지 않도록 별도 접두사에 마운트한다.
    app.mount("/assets", StaticFiles(directory=FRONT_DIR), name="assets")

    return app
