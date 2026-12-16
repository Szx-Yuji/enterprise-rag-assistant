"""Report known, unpatched advisories without repeating scheduled failure emails."""

import json
import sys
from pathlib import Path

KNOWN_UNPATCHED = {
    ("chromadb", "1.5.9"): {
        "PYSEC-2026-311",
        "PYSEC-2026-3813",
        "PYSEC-2026-3814",
        "PYSEC-2026-3815",
    },
    ("orjson", "3.12.0"): {
        "PYSEC-2026-4403",
        "PYSEC-2026-4404",
        "PYSEC-2026-4405",
        "PYSEC-2026-4406",
    },
}


def main(report_path: Path) -> int:
    report = json.loads(report_path.read_text(encoding="utf-8"))
    reviewed = set()
    for dependency in report["dependencies"]:
        if "skip_reason" in dependency:
            print("::error::Python audit was incomplete. See python-dependency-audit.")
            return 1
        name, version = dependency["name"], dependency["version"]
        known_ids = KNOWN_UNPATCHED.get((name, version), ())
        for finding in dependency["vulns"]:
            advisory = finding["id"]
            if advisory not in known_ids or finding["fix_versions"] != []:
                print(
                    "::error::Python audit found a new advisory or an available fix. "
                    "See python-dependency-audit."
                )
                return 1
            reviewed.add((name, version, advisory))

    if not reviewed:
        print("::error::Python audit failed without reporting any findings.")
        return 1

    print(
        "::warning::Known Python advisories still have no published fix. "
        "See python-dependency-audit."
    )
    for name, version, advisory in sorted(reviewed):
        print(f"{name} {version} {advisory}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
