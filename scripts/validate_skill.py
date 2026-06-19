from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"
REQUIRED_REFS = [
    "references/01-boundaries.md",
    "references/02-workflow.md",
    "references/03-section-patterns.md",
    "references/04-style-dna.md",
    "references/05-expression-pattern-bank.md",
    "references/06-rewrite-rules.md",
    "references/07-output-contracts.md",
    "references/08-quality-checklist.md",
    "references/09-micro-style-fingerprint.md",
    "references/10-before-after-style-calibration.md",
    "references/11-anti-generic-academic-tone.md",
    "references/12-eight-layer-reasoning-map.md",
    "references/13-nine-module-constraint-architecture.md",
    "references/14-high-fidelity-evaluation-rubric.md",
    "references/close-reading-index.md",
    "references/test-cases.md",
]


def frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    data: dict[str, str] = {}
    current_key = None
    for line in match.group(1).splitlines():
        if not line.strip():
            continue
        if not line.startswith(" ") and ":" in line:
            key, value = line.split(":", 1)
            current_key = key.strip()
            data[current_key] = value.strip()
        elif current_key:
            data[current_key] += "\n" + line.strip()
    return data


def main() -> int:
    errors: list[str] = []
    text = SKILL.read_text()
    meta = frontmatter(text)
    if set(meta) != {"name", "description"}:
        errors.append("frontmatter must contain only name and description")
    if meta.get("name") != "liu-shunjia-academic-style":
        errors.append("name must be liu-shunjia-academic-style")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", meta.get("name", "")):
        errors.append("name must be lowercase kebab-case")
    description = meta.get("description", "").lower()
    for token in ["use this skill", "chinese empirical economics", "do not use"]:
        if token not in description:
            errors.append(f"description missing trigger phrase: {token}")
    for rel in REQUIRED_REFS:
        if not (ROOT / rel).exists():
            errors.append(f"missing reference: {rel}")
        elif (ROOT / rel).stat().st_size == 0:
            errors.append(f"empty reference: {rel}")
    if len(text.splitlines()) > 180:
        errors.append("SKILL.md should stay compact; line count exceeds 180")
    if "不得自行補全" not in text and "不能自行補全" not in text:
        errors.append("SKILL.md should forbid fabricating missing information")
    if (ROOT / "references" / "sources").exists():
        errors.append("raw source corpus should not be bundled under references/sources")
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: skill structure validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
