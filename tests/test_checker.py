import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.cosmetic_ad_checker import CosmeticAdChecker


def test_detect_multiple_violations() -> None:
    checker = CosmeticAdChecker("data/prohibited_expressions.json")
    text = "이 제품은 여드름 치료와 100% 완치를 보장하는 기적의 세럼입니다."

    violations = checker.detect(text)

    matched = {v.matched_pattern for v in violations}
    assert "여드름 치료" in matched
    assert "100%" in matched
    assert "완치" in matched
    assert "기적" in matched


def test_replace_with_suggestions() -> None:
    checker = CosmeticAdChecker("data/prohibited_expressions.json")
    text = "부작용 없음, 즉시 효과"

    violations = checker.detect(text)
    converted = checker.replace(text, violations)

    assert "부작용 없음" not in converted
    assert "즉시 효과" not in converted
    assert "인체적용시험에서 개선 경향 확인" in converted
