"""도메인 규칙 단위 테스트. DB와 서버 없이 돈다."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from back.domain import rules  # noqa: E402
from back.domain.errors import Conflict, InvalidState  # noqa: E402


class RulesTest(unittest.TestCase):
    def test_normalize_phone(self):
        self.assertEqual(rules.normalize_phone("01012345678"), "010-1234-5678")
        self.assertEqual(rules.normalize_phone("011-123-4567"), "011-123-4567")
        with self.assertRaises(ValueError):
            rules.normalize_phone("123")

    def test_enrollable_order(self):
        # 마감 > 중복 > 정원 순서로 검사한다
        with self.assertRaises(InvalidState):
            rules.ensure_enrollable("closed", already_active=True, enrolled=12, capacity=12)
        with self.assertRaisesRegex(Conflict, "이미 신청"):
            rules.ensure_enrollable("open", already_active=True, enrolled=12, capacity=12)
        with self.assertRaisesRegex(Conflict, "정원"):
            rules.ensure_enrollable("open", already_active=False, enrolled=12, capacity=12)
        rules.ensure_enrollable("open", already_active=False, enrolled=11, capacity=12)

    def test_seats_and_rate(self):
        self.assertEqual(rules.remaining_seats(12, 15), 0)
        self.assertEqual(rules.attendance_rate(1, 8), 12)
        self.assertEqual(rules.attendance_rate(0, 0), 0)


if __name__ == "__main__":
    unittest.main()
