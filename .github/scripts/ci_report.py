#!/usr/bin/env python3
"""Parse Gradle JUnit, JaCoCo, and Checkstyle XML reports into a Markdown summary."""

import glob
import os
import sys
import xml.etree.ElementTree as ET

MARKER = "<!-- mopl-ci-report -->"
COVERAGE_TARGET = 80.0


def parse_junit(pattern: str):
    total = failures = errors = skipped = 0
    failed_cases = []
    for path in sorted(glob.glob(pattern)):
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue
        suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
        for suite in suites:
            total += int(suite.attrib.get("tests", 0))
            failures += int(suite.attrib.get("failures", 0))
            errors += int(suite.attrib.get("errors", 0))
            skipped += int(suite.attrib.get("skipped", 0))
            for tc in suite.findall("testcase"):
                fail = tc.find("failure")
                err = tc.find("error")
                node = fail if fail is not None else err
                if node is not None:
                    cls = tc.attrib.get("classname", "").split(".")[-1]
                    name = tc.attrib.get("name", "")
                    msg = (node.attrib.get("message") or (node.text or "")).strip().splitlines()
                    short_msg = msg[0][:140] if msg else "Assertion/Error"
                    failed_cases.append(f"`{cls}.{name}` — {short_msg}")
    failed = failures + errors
    passed = max(total - failed - skipped, 0)
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "failed_cases": failed_cases,
    }


def parse_jacoco(xml_path: str):
    if not os.path.exists(xml_path):
        return None
    root = ET.parse(xml_path).getroot()
    counters = {}
    for counter in root.findall("counter"):
        ctype = counter.attrib["type"]
        missed = int(counter.attrib["missed"])
        covered = int(counter.attrib["covered"])
        total = missed + covered
        pct = (covered / total * 100.0) if total > 0 else 0.0
        counters[ctype] = {"missed": missed, "covered": covered, "total": total, "pct": pct}
    return counters


def parse_checkstyle(paths):
    violations = []
    for path in paths:
        if not os.path.exists(path):
            continue
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue
        for file_el in root.findall("file"):
            fname = file_el.attrib.get("name", "").replace("\\", "/")
            idx = fname.find("src/")
            short_name = fname[idx:] if idx != -1 else os.path.basename(fname)
            for err in file_el.findall("error"):
                line = err.attrib.get("line", "?")
                msg = err.attrib.get("message", "")
                violations.append(f"`{short_name}:{line}` — {msg}")
    return violations


def main():
    gradle_exit = int(os.environ.get("GRADLE_EXIT", "0"))
    junit = parse_junit("build/test-results/test/TEST-*.xml")
    jacoco = parse_jacoco("build/reports/jacoco/test/jacocoTestReport.xml")
    cs_violations = parse_checkstyle([
        "build/reports/checkstyle/main.xml",
        "build/reports/checkstyle/test.xml",
    ])

    line_pct = jacoco["LINE"]["pct"] if jacoco and "LINE" in jacoco else None
    branch_pct = jacoco["BRANCH"]["pct"] if jacoco and "BRANCH" in jacoco else None

    status_icon = "✅" if gradle_exit == 0 else "❌"
    status_text = "성공" if gradle_exit == 0 else "실패"

    lines = [
        MARKER,
        f"## {status_icon} CI 빌드 · 테스트 리포트 ({status_text})",
        "",
        "| 항목 | 결과 | 비고 |",
        "|---|---|---|",
    ]

    # Checkstyle row
    if len(cs_violations) == 0:
        lines.append("| **Checkstyle** | ✅ 통과 | 위반 0건 |")
    else:
        lines.append(f"| **Checkstyle** | ❌ 실패 | 위반 {len(cs_violations)}건 |")

    # Tests row
    if junit["total"] == 0 and gradle_exit != 0:
        lines.append("| **테스트 (JUnit)** | ❌ 미실행 | 컴파일 또는 앞 단계 오류 |")
    elif junit["failed"] == 0:
        lines.append(
            f"| **테스트 (JUnit)** | ✅ 통과 | {junit['passed']}/{junit['total']} 통과"
            f" (스킵 {junit['skipped']}) |"
        )
    else:
        lines.append(
            f"| **테스트 (JUnit)** | ❌ 실패 | 통과 {junit['passed']} / 실패 {junit['failed']}"
            f" / 스킵 {junit['skipped']} (총 {junit['total']}) |"
        )

    # JaCoCo row
    if line_pct is not None:
        cov_icon = "✅" if line_pct >= COVERAGE_TARGET else "⚠️"
        cov_note = (
            f"목표 {COVERAGE_TARGET:.0f}% 달성"
            if line_pct >= COVERAGE_TARGET
            else f"목표 {COVERAGE_TARGET:.0f}% 미만"
        )
        l_cov = jacoco["LINE"]["covered"]
        l_tot = jacoco["LINE"]["total"]
        b_info = f", Branch {branch_pct:.1f}%" if branch_pct is not None else ""
        lines.append(
            f"| **커버리지 (JaCoCo)** | {cov_icon} **{line_pct:.1f}%** | Line {l_cov}/{l_tot}{b_info} ({cov_note}) |"
        )
    else:
        lines.append("| **커버리지 (JaCoCo)** | ➖ 리포트 없음 | 테스트 미실행 또는 리포트 누락 |")

    if junit["failed_cases"]:
        lines.extend(["", "### ❌ 실패한 테스트 (최대 10건)"])
        for item in junit["failed_cases"][:10]:
            lines.append(f"- {item}")

    if cs_violations:
        lines.extend(["", "### ⚠️ Checkstyle 위반 (최대 10건)"])
        for item in cs_violations[:10]:
            lines.append(f"- {item}")

    report_md = "\n".join(lines) + "\n"

    report_file = os.environ.get("REPORT_FILE", "build/ci-report.md")
    os.makedirs(os.path.dirname(report_file) or ".", exist_ok=True)
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(report_md)

    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as f:
            f.write(report_md)

    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output and line_pct is not None:
        with open(github_output, "a", encoding="utf-8") as f:
            f.write(f"coverage={line_pct:.1f}\n")

    sys.stdout.write(report_md)


if __name__ == "__main__":
    main()
