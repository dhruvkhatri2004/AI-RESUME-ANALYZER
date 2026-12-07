from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from preprocess import preprocess


# ---------------- Skill gap (from Day 7) ----------------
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


# ---------------- Text similarity (new) ----------------
def tfidf_similarity(resume_processed, jd_processed, corpus_processed=None):
    """Cosine similarity (0-100) between two already-processed texts.
    corpus_processed: optional list of more processed texts, used so that
    the IDF weights are learned from many documents, not only two."""
    if not resume_processed.strip() or not jd_processed.strip():
        return 0.0

    docs = [resume_processed, jd_processed]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    vectorizer.fit((corpus_processed or []) + docs)

    vectors = vectorizer.transform(docs)
    score = cosine_similarity(vectors[0], vectors[1])[0][0]
    return round(float(score) * 100, 2)


def text_similarity(resume_text, jd_text, corpus_texts=None):
    """Same as tfidf_similarity, but takes raw text and cleans it first."""
    _, resume_p = preprocess(resume_text)
    _, jd_p = preprocess(jd_text)
    corpus_p = [preprocess(t)[1] for t in corpus_texts] if corpus_texts else None
    return tfidf_similarity(resume_p, jd_p, corpus_p)