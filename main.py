"""실행 진입점. 실제 앱 코드는 src/back, 화면은 src/front에 있다."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import uvicorn  # noqa: E402

from back.app import create_app  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="4050 AI 교육 서버")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    print(f"서버 시작: http://{args.host}:{args.port}")
    uvicorn.run(create_app(), host=args.host, port=args.port)


if __name__ == "__main__":
    main()
