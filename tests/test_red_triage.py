"""Red-test triage in a delivery (`## Red triage`, ADR-0029)."""
import pytest

from _shared import testcheck

OK_LINES = (
    "- tests/test_booking.py::test_book_slot: bug — the slot was booked twice, the code was fixed\n"
    "- tests/test_login.py: stale — the login route moved to /session, the contract changed on purpose\n"
    "* e2e/checkout.spec.ts: flaky — the mail server was not up when the test started\n"
)


def test_a_missing_section_is_fine():
    assert testcheck.triage_problems("") == [] and testcheck.triage_problems(None) == []


def test_valid_lines_pass():
    assert testcheck.triage_problems(OK_LINES) == []


@pytest.mark.parametrize("line", [
    "- tests/test_a.py::test_x: weakened — made it pass",
    "- tests/test_a.py::test_x: stale",
    "- tests/test_a.py::test_x: stale — ok",
    "- tests/test_a.py::test_x — the contract changed on purpose",
])
def test_a_line_without_a_class_or_a_real_reason_is_a_problem(line):
    problems = testcheck.triage_problems(line)
    assert len(problems) == 1 and "bug|stale|flaky" in problems[0]


def test_the_class_is_case_insensitive():
    assert testcheck.triage_problems("- tests/a.py: STALE — the route was renamed on purpose") == []


def test_check_delivery_reports_a_bad_triage_line():
    delivery = testcheck.parse_delivery("## Red triage\n\n- tests/a.py: made it green\n")
    task = type("T", (), {"type": "task", "id": "TK-001", "body": "", "meta": {}})()
    problems = testcheck.check_delivery(delivery, task, None, __import__("pathlib").Path("."))
    assert any("Red triage" in p for p in problems)


@pytest.mark.parametrize("path,expected", [
    ("tests/test_booking.py", True), ("src/booking_test.go", True), ("web/app.test.tsx", True),
    ("web/app.spec.ts", True), ("e2e/checkout.ts", True), ("spec/models/user_spec.rb", True),
    ("src/booking.py", False), ("docs/testing.md", False), ("src/contest.py", False),
])
def test_test_files_are_recognised_by_convention(path, expected):
    assert testcheck.looks_like_test_file(path) is expected
