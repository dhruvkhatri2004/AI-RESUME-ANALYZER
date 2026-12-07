def skill_gap(resume_skills, jd_required, jd_preferred=None):
    """Compares resume skills with job skills.
    Required skills count 1 point each, preferred skills count 0.5 each."""
    resume = set(resume_skills)
    required = set(jd_required)
    preferred = set(jd_preferred or []) - required

    matched_required = sorted(required & resume)
    missing_required = sorted(required - resume)
    matched_preferred = sorted(preferred & resume)
    missing_preferred = sorted(preferred - resume)
    extra = sorted(resume - required - preferred)

    total_weight = len(required) * 1.0 + len(preferred) * 0.5
    earned = len(matched_required) * 1.0 + len(matched_preferred) * 0.5
    percent = round(earned / total_weight * 100, 2) if total_weight else 0.0

    return {
        "match_percent": percent,
        "matched_required": matched_required,
        "missing_required": missing_required,
        "matched_preferred": matched_preferred,
        "missing_preferred": missing_preferred,
        "extra_skills": extra,
    }