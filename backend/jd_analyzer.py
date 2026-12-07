import re
from skill_extractor import load_skills, find_skills

PREFERRED_CUE = re.compile(
    r"\b(preferred|nice to have|good to have|bonus|a plus|is a plus|added advantage|desirable)\b",
    re.I,
)
REQUIRED_CUE = re.compile(
    r"\b(required|requirements?|must have|mandatory|qualifications?|responsibilities|what you will need)\b",
    re.I,
)


def analyze_jd(jd_text):
    """Returns the required and preferred skills of a job description."""
    skills = load_skills()
    mode = "required"
    required, preferred = set(), set()

    for line in jd_text.splitlines():
        line = line.strip()
        if not line:
            continue

        line_mode = mode
        is_short = len(line.split()) <= 6

        if PREFERRED_CUE.search(line):
            line_mode = "preferred"
            if is_short:
                mode = "preferred"
        elif REQUIRED_CUE.search(line):
            line_mode = "required"
            if is_short:
                mode = "required"

        found = find_skills(line, skills)
        if line_mode == "preferred":
            preferred.update(found)
        else:
            required.update(found)

    preferred -= required
    return {"required": sorted(required), "preferred": sorted(preferred)}