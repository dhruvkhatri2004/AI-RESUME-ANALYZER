CATEGORIES = {
    "Programming Languages": [
        "python", "java", "c++", "c#", "javascript", "typescript", "php",
        "kotlin", "swift", "matlab", "bash", "c", "r", "go",
    ],
    "Web Development": [
        "html", "css", "react", "angular", "vue", "node.js", "express",
        "django", "flask", "fastapi", "bootstrap", "tailwind", "rest api",
        "json", "spring boot",
    ],
    "Databases": [
        "sql", "mysql", "postgresql", "mongodb", "sqlite", "oracle",
        "redis", "firebase", "dbms",
    ],
    "Data Science and AI": [
        "machine learning", "deep learning", "nlp", "computer vision",
        "data analysis", "data visualization", "data science", "pandas",
        "numpy", "scikit-learn", "tensorflow", "keras", "pytorch",
        "opencv", "matplotlib", "seaborn", "statistics",
        "power bi", "tableau", "excel",
    ],
    "Cloud and DevOps": [
        "aws", "azure", "google cloud", "docker", "kubernetes", "jenkins",
        "devops", "linux", "cloud computing",
    ],
    "Tools and Practices": [
        "git", "github", "postman", "jira", "figma", "selenium", "agile",
    ],
    "Computer Science Fundamentals": [
        "data structures", "algorithms", "oop", "operating system",
        "computer networks", "cybersecurity", "ethical hacking",
        "iot", "blockchain",
    ],
    "Mobile": ["android", "flutter"],
    "Soft Skills": [
        "communication", "teamwork", "leadership", "problem solving",
        "time management", "critical thinking",
    ],
}

SKILL_TO_CATEGORY = {}
for category, names in CATEGORIES.items():
    for name in names:
        SKILL_TO_CATEGORY[name] = category


def categorize(skills):
    """Groups a list of skills by category."""
    grouped = {}
    for skill in skills:
        category = SKILL_TO_CATEGORY.get(skill, "Other")
        grouped.setdefault(category, []).append(skill)
    return {cat: sorted(items) for cat, items in grouped.items()}