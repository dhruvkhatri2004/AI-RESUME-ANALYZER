import re

ACTION_VERBS = [
    "developed", "built", "designed", "implemented", "created", "led",
    "managed", "analyzed", "optimized", "deployed", "improved", "automated",
    "integrated", "tested", "launched", "collaborated", "engineered",
]


def completeness_score(info, sections, experience):
    """Checks that the resume has the important parts. Returns (score, missing)."""
    checks = {
        "name": bool(info["name"]),
        "email": bool(info["email"]),
        "phone number": bool(info["phone"]),
        "Education section": "education" in sections,
        "Skills section": "skills" in sections,
        "Projects section": "projects" in sections,
        "Experience or Internship": "experience" in sections or experience["has_internship"],
        "LinkedIn or GitHub link": bool(info["links"]["linkedin"] or info["links"]["github"]),
    }
    missing = [name for name, ok in checks.items() if not ok]
    score = round((len(checks) - len(missing)) / len(checks) * 100, 2)
    return score, missing


def length_score(text):
    """Best length is roughly 200 to 900 words (one or two pages)."""
    words = len(text.split())
    if 200 <= words <= 900:
        return 100.0, words
    if 120 <= words < 200 or 900 < words <= 1200:
        return 60.0, words
    return 30.0, words


def grade(score):
    if score >= 80:
        return "Excellent match"
    if score >= 60:
        return "Good match"
    if score >= 40:
        return "Average match"
    return "Needs improvement"


def build_suggestions(gap, missing_parts, word_count, text, info,
                      experience, jd_experience):
    """Creates a list of simple, actionable suggestions."""
    tips = []

    if gap["missing_required"]:
        top = ", ".join(gap["missing_required"][:6])
        tips.append(
            f"Add these required skills if you really have them: {top}. "
            "If you do not, learn them or build a small project that uses them."
        )
    if gap["missing_preferred"]:
        top = ", ".join(gap["missing_preferred"][:4])
        tips.append(f"Nice-to-have skills that would strengthen your resume: {top}.")

    for part in missing_parts:
        if part == "Projects section":
            tips.append("Add a Projects section with 2-3 projects and the technologies used.")
        elif part == "Skills section":
            tips.append("Add a clear Skills section listing your technical skills.")
        elif part == "Education section":
            tips.append("Add an Education section with your degree, college and CGPA.")
        elif part == "Experience or Internship":
            tips.append("Add internships, training or freelance work. If you have none, "
                        "describe your best projects in detail.")
        elif part == "LinkedIn or GitHub link":
            tips.append("Add your GitHub and LinkedIn links so recruiters can see your work.")
        elif part == "email":
            tips.append("Add a professional email address at the top of the resume.")
        elif part == "phone number":
            tips.append("Add your phone number at the top of the resume.")
        elif part == "name":
            tips.append("Put your full name clearly at the top of the resume.")

    if word_count < 200:
        tips.append(f"The resume is short ({word_count} words). Add more detail about "
                    "projects, skills and achievements.")
    elif word_count > 900:
        tips.append(f"The resume is long ({word_count} words). Keep it to one or two pages.")

    low = text.lower()
    verbs_used = sum(1 for v in ACTION_VERBS if re.search(r"\b" + v + r"\b", low))
    if verbs_used < 3:
        tips.append("Start bullet points with action verbs such as developed, built, "
                    "designed or implemented.")

    numbers = re.findall(r"\d+\s*%|\d+\+|\b\d{2,}\b", text)
    if len(numbers) < 3:
        tips.append("Add numbers to show impact (for example: 'improved accuracy by 12%' "
                    "or 'built a system used by 50 users').")

    if (jd_experience["years_mentioned"] > 0
            and experience["years_mentioned"] < jd_experience["years_mentioned"]):
        tips.append(
            f"The job asks for about {jd_experience['years_mentioned']:g} years of "
            "experience. Highlight internships, projects and relevant work to "
            "show equivalent experience."
        )

    if not tips:
        tips.append("Great resume! Keep it updated and tailor it to each job.")
    return tips