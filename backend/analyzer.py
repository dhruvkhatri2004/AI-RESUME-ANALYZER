from extractor import extract_all, extract_sections
from skill_extractor import extract_skills, extract_experience
from jd_analyzer import analyze_jd
from matcher import skill_gap, text_similarity
from skill_categories import categorize
from suggestions import (
    completeness_score, length_score, grade, build_suggestions,
)

WEIGHTS = {"skills": 0.50, "text": 0.20, "completeness": 0.20, "length": 0.10}
TEXT_FULL_MARKS_AT = 40.0   # a similarity of 40% or more counts as 100%


def analyze(resume_text, jd_text):
    """Takes raw resume text and job description text; returns the full report."""
    # 1. Extract information from the resume
    info = extract_all(resume_text)
    sections = extract_sections(resume_text)
    skills = extract_skills(resume_text)["all"]
    experience = extract_experience(resume_text)

    # 2. Analyze the job description
    jd = analyze_jd(jd_text)
    jd_experience = extract_experience(jd_text)

    # 3. Compare
    gap = skill_gap(skills, jd["required"], jd["preferred"])
    similarity = text_similarity(resume_text, jd_text)

    # 4. Component scores (each out of 100)
    skill_score = gap["match_percent"]
    text_score = round(min(similarity / TEXT_FULL_MARKS_AT, 1.0) * 100, 2)
    complete_score, missing_parts = completeness_score(info, sections, experience)
    len_score, word_count = length_score(resume_text)

    # 5. Final score
    final = round(
        skill_score * WEIGHTS["skills"]
        + text_score * WEIGHTS["text"]
        + complete_score * WEIGHTS["completeness"]
        + len_score * WEIGHTS["length"],
        2,
    )

        # 6. Suggestions
    suggestions = build_suggestions(
        gap, missing_parts, word_count, resume_text, info, experience, jd_experience
    )

    # 7. Warnings
    warnings = []
    if not jd["required"] and not jd["preferred"]:
        warnings.append(
            "No known skills were found in the job description, so the skill "
            "match is 0. Paste a fuller job description, or add its skills to skills.txt."
        )
    if not skills:
        warnings.append(
            "No known skills were found in the resume. Make sure it has a clear Skills section."
        )

    return {
        "final_score": final,
        "grade": grade(final),
        "warnings": warnings,
        "score_breakdown": {
            "skill_match": skill_score,
            "text_similarity_raw": similarity,
            "text_similarity_scaled": text_score,
            "completeness": complete_score,
            "length_format": len_score,
        },
        "candidate": {
            "name": info["name"],
            "email": info["email"],
            "phone": info["phone"],
            "links": info["links"],
            "education": info["education"],
            "experience": experience,
            "sections_found": info["sections_found"],
        },
        "skills_found": skills,
        "skills_by_category": categorize(skills),
        "jd_required_skills": jd["required"],
        "jd_preferred_skills": jd["preferred"],
        "matched_skills": gap["matched_required"] + gap["matched_preferred"],
        "missing_required_skills": gap["missing_required"],
        "missing_preferred_skills": gap["missing_preferred"],
        "suggestions": suggestions,
    }