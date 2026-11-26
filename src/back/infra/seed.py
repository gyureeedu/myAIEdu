from datetime import date, timedelta

from .database import transaction

COURSE = (
    "4050 AI 업무 실습 8주",
    "AI에 관심은 있지만 진입 장벽을 느끼는 40~50대를 위한 과정. "
    "이론보다 내 업무로 직접 해보는 실습 중심, 매 회차 5분 안전 교육.",
)

# (week_no, stage, title, practice, safety_topic)
# safety_topic은 초안입니다. 확정 후 이 파일만 고치면 됩니다.
LESSONS = [
    (1, "친해지기", "AI와 첫 대화",
     "챗봇에게 오늘 일정 정리, 맛집 추천 같은 가벼운 질문을 던져 보며 화면과 친해집니다.",
     "AI는 틀릴 수 있다: 답을 그대로 믿지 않는 습관"),
    (2, "친해지기", "프롬프트 기본기",
     "역할, 목적, 형식을 넣어 같은 질문을 3가지 방식으로 바꿔 보고 결과 차이를 비교합니다.",
     "개인정보와 회사 기밀은 입력하지 않기"),
    (3, "업무 실습", "업무 글쓰기: 보고서·메일 초안 10분 완성",
     "① 이번 주 실제 메일·보고서의 목적, 읽는 사람, 핵심 3줄을 입력 "
     "② 초안을 받고 '더 정중하게', '절반 길이로'로 2~3번 다듬기 "
     "③ 내 말투로 검토한 뒤 실제 업무에 사용",
     "AI가 쓴 글도 보낸 사람은 나: 사실관계 직접 확인"),
    (4, "업무 실습", "정보 정리",
     "긴 자료나 회의 메모를 요약하고, 핵심·할 일·마감으로 나눠 표로 정리합니다.",
     "출처 확인: 숫자와 고유명사는 원문으로 검증"),
    (5, "업무 실습", "문서 작성",
     "제안서, 안내문, 공지문 같은 내 업무 문서의 뼈대를 만들고 문장을 다듬습니다.",
     "저작권과 인용: 남의 글을 그대로 가져오지 않기"),
    (6, "업무 실습", "발표 자료",
     "발표 주제로 슬라이드 구성안과 발표 멘트를 만들고 예상 질문까지 뽑아 봅니다.",
     "이미지와 자료 사용 시 권리 확인"),
    (7, "맞춤 활용", "업종·업무 맞춤 활용",
     "내 업종(영업, 관리, 매장 운영 등)에서 반복되는 일을 골라 나만의 프롬프트 템플릿을 만듭니다.",
     "고객 정보 보호: 이름, 연락처, 거래 내용 가리기"),
    (8, "마무리", "안전 수칙과 업무 개선 프로젝트 발표",
     "8주간 만든 결과를 묶어 '내 업무 개선 프로젝트'로 발표하고 안전 수칙 체크리스트를 완성합니다.",
     "AI 사용 안전 수칙 총정리와 사기·딥페이크 주의"),
]


def seed(conn):
    """과정이 하나도 없을 때만 초기 데이터를 넣는다. 이미 있으면 아무것도 하지 않는다."""
    if conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]:
        return
    with transaction(conn):
        course_id = conn.execute(
            "INSERT INTO courses (title, description, total_weeks) VALUES (?, ?, 8)", COURSE
        ).lastrowid
        conn.executemany(
            "INSERT INTO lessons (course_id, week_no, stage, title, practice, safety_topic) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            [(course_id, *lesson) for lesson in LESSONS],
        )
        # 샘플 기수 2개 (시작일은 실행일 기준으로 자동 계산)
        today = date.today()
        for i, (name, capacity) in enumerate([("1기", 12), ("2기", 12)], start=1):
            start = today + timedelta(days=14 * i)
            conn.execute(
                "INSERT INTO cohorts (course_id, name, start_date, capacity) VALUES (?, ?, ?, ?)",
                (course_id, f"{start:%Y-%m} {name}", start.isoformat(), capacity),
            )
