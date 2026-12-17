import argparse
import json
import os
import platform
import sys
import time
import unittest
from datetime import datetime, timezone


class JsonTestResult(unittest.TextTestResult):
    """Collect per-test execution details alongside standard unittest output."""

    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.records: list[dict] = []
        self._started_at: dict[unittest.TestCase, float] = {}

    def startTest(self, test):
        self._started_at[test] = time.perf_counter()
        super().startTest(test)

    def _record(self, test, status: str, err=None):
        elapsed_ms = round((time.perf_counter() - self._started_at.get(test, time.perf_counter())) * 1000, 2)
        test_id = test.id()
        parts = test_id.split(".")
        entry = {
            "testId": test_id,
            "module": parts[0] if len(parts) > 0 else "",
            "className": parts[-2] if len(parts) >= 2 else "",
            "methodName": parts[-1] if parts else test_id,
            "description": test.shortDescription() or "",
            "status": status,
            "durationMs": elapsed_ms,
        }
        if err is not None:
            entry["error"] = self._exc_info_to_string(err, test)
        self.records.append(entry)

    def addSuccess(self, test):
        super().addSuccess(test)
        self._record(test, "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._record(test, "FAIL", err)

    def addError(self, test, err):
        super().addError(test, err)
        self._record(test, "ERROR", err)

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        entry = {
            "testId": test.id(),
            "status": "SKIPPED",
            "reason": reason,
            "durationMs": 0.0,
        }
        self.records.append(entry)


def run_with_json_report(output_path: str, test_dir: str = "tests") -> int:
    """Discover and execute unittest suite, then save a structured JSON evidence report."""
    suite = unittest.defaultTestLoader.discover(start_dir=test_dir, pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2, resultclass=JsonTestResult)

    start_time = time.perf_counter()
    result: JsonTestResult = runner.run(suite)
    total_duration = round(time.perf_counter() - start_time, 4)

    total = result.testsRun
    failed = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped)
    passed = total - failed - errors - skipped

    report = {
        "project": "Medical Appointment Scheduling System for a Clinic",
        "phase": "Week 2 - Component Unit Testing",
        "member": "Ca Ngoc Tan (TV1)",
        "timestampUtc": datetime.now(timezone.utc).isoformat(),
        "timestampLocal": datetime.now().astimezone().isoformat(),
        "environment": {
            "pythonVersion": platform.python_version(),
            "os": platform.platform(),
            "testDirectory": test_dir,
        },
        "summary": {
            "total": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "skipped": skipped,
            "success": result.wasSuccessful(),
            "passRatePercent": round((passed / total) * 100, 2) if total else 0.0,
            "durationSeconds": total_duration,
        },
        "tests": result.records,
    }

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"\nJSON evidence report written to: {output_path}")
    return 0 if result.wasSuccessful() else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Run unit tests and export a JSON evidence report.")
    parser.add_argument(
        "--output",
        default="docs/evidence/CaNgocTan-week2-unit-test-report.json",
        help="Path to write the JSON test report",
    )
    parser.add_argument("--test-dir", default="tests", help="Directory containing test_*.py files")
    args = parser.parse_args()
    return run_with_json_report(output_path=args.output, test_dir=args.test_dir)


if __name__ == "__main__":
    sys.exit(main())
