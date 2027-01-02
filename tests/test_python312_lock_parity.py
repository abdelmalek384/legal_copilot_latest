"""Guard exact direct pins against drift in the generated Python 3.12 lock."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
DIRECT_PIN = re.compile(r"^([A-Za-z0-9_.-]+)==([^;\s]+)")
LOCK_PIN = re.compile(r"^([A-Za-z0-9_.-]+)==([^\\\s]+)")


def _pins(path: Path, pattern: re.Pattern[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(raw_line.strip())
        if match:
            result[match.group(1).lower().replace("_", "-")] = match.group(2)
    return result


class Python312LockParityTests(unittest.TestCase):
    def test_exact_requirements_are_pinned_to_same_versions_in_lock(self):
        direct = _pins(ROOT / "requirements.txt", DIRECT_PIN)
        locked = _pins(ROOT / "requirements-py312.lock", LOCK_PIN)
        mismatches = {
            name: {"requirements.txt": version, "requirements-py312.lock": locked.get(name)}
            for name, version in direct.items()
            if locked.get(name) != version
        }
        self.assertEqual(
            mismatches,
            {},
            "Regenerate requirements-py312.lock with the documented Python 3.12 "
            "pip-tools command; do not hand-edit generated hashes.",
        )


if __name__ == "__main__":
    unittest.main()
