"""Require executed PostgreSQL system cases in the combined CI JUnit report."""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def main(path: Path) -> None:
    cases = list(ET.parse(path).iter("testcase"))
    system = [case for case in cases if "test_learning_journeys" in case.get("classname", "")]
    if not system:
        raise SystemExit("Required PostgreSQL system tests were not collected")
    if any(case.find("skipped") is not None for case in system):
        raise SystemExit("Required PostgreSQL system tests were skipped")
    if any(case.find("failure") is not None or case.find("error") is not None for case in system):
        raise SystemExit("Required PostgreSQL system tests failed")
    print(f"Verified {len(system)} executed PostgreSQL system cases")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
