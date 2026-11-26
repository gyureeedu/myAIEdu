"""경로 설정. 폴더 위치가 바뀌면 이 파일만 고친다."""
from pathlib import Path

BACK_DIR = Path(__file__).resolve().parent      # src/back
SRC_DIR = BACK_DIR.parent                        # src
PROJECT_ROOT = SRC_DIR.parent                    # myAIEdu

FRONT_DIR = SRC_DIR / "front"
DEFAULT_DB = PROJECT_ROOT / "data" / "edu.db"    # 런타임 데이터는 소스 밖(루트 data/)에 둔다
SCHEMA_FILE = BACK_DIR / "infra" / "schema.sql"
