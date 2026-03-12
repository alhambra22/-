from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass
class Violation:
    rule_id: str
    category: str
    matched_pattern: str
    span_start: int
    span_end: int
    suggestion: str


class CosmeticAdChecker:
    """한국 화장품 광고 문구에서 금지표현을 점검하고 대체표현을 제안한다."""

    def __init__(self, rules_path: str | Path) -> None:
        self.rules_path = Path(rules_path)
        self.rules = self._load_rules()

    def _load_rules(self) -> list[dict]:
        with self.rules_path.open("r", encoding="utf-8") as f:
            payload = json.load(f)
        return payload["rules"]

    @staticmethod
    def _normalize(text: str) -> str:
        return re.sub(r"\s+", " ", text.strip().lower())

    def detect(self, text: str) -> list[Violation]:
        normalized = self._normalize(text)
        violations: list[Violation] = []

        for rule in self.rules:
            suggestion = rule["replacement_candidates"][0]
            for pattern in rule["prohibited_patterns"]:
                p = self._normalize(pattern)
                for match in re.finditer(re.escape(p), normalized):
                    violations.append(
                        Violation(
                            rule_id=rule["id"],
                            category=rule["category"],
                            matched_pattern=pattern,
                            span_start=match.start(),
                            span_end=match.end(),
                            suggestion=suggestion,
                        )
                    )
        return sorted(violations, key=lambda v: (v.span_start, v.span_end))

    def replace(self, text: str, violations: Iterable[Violation]) -> str:
        replaced = text
        # 긴 패턴부터 치환해서 중복 치환을 줄인다.
        for violation in sorted(violations, key=lambda v: len(v.matched_pattern), reverse=True):
            replaced = re.sub(
                re.escape(violation.matched_pattern),
                violation.suggestion,
                replaced,
                flags=re.IGNORECASE,
            )
        return replaced


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="화장품 광고 금지표현 점검기")
    parser.add_argument("text", help="점검할 광고 문구")
    parser.add_argument(
        "--rules",
        default="data/prohibited_expressions.json",
        help="규칙 데이터 JSON 경로",
    )
    parser.add_argument(
        "--auto-replace",
        action="store_true",
        help="금지표현을 추천 대체표현으로 치환",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    checker = CosmeticAdChecker(args.rules)
    violations = checker.detect(args.text)

    if not violations:
        print("금지표현이 탐지되지 않았습니다.")
        return

    print(f"총 {len(violations)}건 탐지")
    for idx, v in enumerate(violations, start=1):
        print(
            f"[{idx}] rule={v.rule_id} | category={v.category} | "
            f"matched='{v.matched_pattern}' | suggestion='{v.suggestion}'"
        )

    if args.auto_replace:
        converted = checker.replace(args.text, violations)
        print("\n[치환 결과]")
        print(converted)


if __name__ == "__main__":
    main()
