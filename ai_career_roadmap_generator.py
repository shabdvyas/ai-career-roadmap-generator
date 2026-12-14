"""AI Career Roadmap Generator.

Builds a month-by-month skill, project and milestone plan for a target
role, based on the skills you already have and the hours you can study.
Pure standard library, no API keys needed.
"""

from dataclasses import dataclass, field

# Each role: ordered phases of (skill, difficulty 1-5, project idea).
ROLES = {
    "AI Engineer": [
        ("Python programming", 2, "Build a CLI chatbot with file memory"),
        ("Maths for ML (linear algebra, probability)", 4, "Implement linear regression from scratch"),
        ("Machine learning with scikit-learn", 3, "Train a house-price prediction model"),
        ("Deep learning with PyTorch", 4, "Train an image classifier on CIFAR-10"),
        ("NLP and transformers", 5, "Fine-tune a sentiment analysis model"),
        ("LLM apps and agents", 4, "Build a RAG assistant over your own PDFs"),
        ("MLOps and deployment", 3, "Deploy a model API with Docker"),
        ("Portfolio and interviews", 2, "Publish 3 polished projects with READMEs"),
    ],
    "Web Developer": [
        ("HTML and CSS", 1, "Clone a landing page pixel-perfectly"),
        ("JavaScript fundamentals", 2, "Build a to-do app with local storage"),
        ("React", 3, "Build a weather dashboard with an API"),
        ("Node.js and Express", 3, "Build a REST API for a blog"),
        ("Databases (SQL)", 3, "Add user accounts and posts to the blog"),
        ("Testing and deployment", 2, "Deploy with CI on GitHub Actions"),
        ("Portfolio and interviews", 2, "Ship one full-stack product end to end"),
    ],
    "Data Analyst": [
        ("Excel and spreadsheets", 1, "Analyse a sales dataset with pivot tables"),
        ("SQL", 2, "Answer 20 business questions on a sample DB"),
        ("Python with pandas", 3, "Clean and explore a messy Kaggle dataset"),
        ("Statistics", 3, "Run A/B test analysis with confidence intervals"),
        ("Visualisation (matplotlib / Power BI)", 2, "Build an executive sales dashboard"),
        ("Storytelling with data", 2, "Present one insight report to a stakeholder"),
    ],
    "Cybersecurity Analyst": [
        ("Networking fundamentals", 3, "Map your home network and open ports"),
        ("Linux basics", 2, "Harden a Linux VM step by step"),
        ("Python for security", 3, "Write a port scanner and log analyser"),
        ("Web security (OWASP Top 10)", 4, "Complete PortSwigger labs"),
        ("SIEM and incident response", 4, "Investigate a simulated breach"),
        ("Certifications (Security+)", 3, "Pass a full mock exam above 85%"),
    ],
}


@dataclass
class RoadmapMonth:
    month: int
    skill: str
    project: str
    study_hours: float
    milestone: str


@dataclass
class Roadmap:
    role: str
    months: list = field(default_factory=list)
    skipped: list = field(default_factory=list)
    total_hours: float = 0.0


def build_roadmap(role: str, current_skills=None, hours_per_week: float = 10,
                  target_months: int = 12) -> Roadmap:
    """Create a roadmap, skipping skills already known.

    Harder skills get proportionally more weeks. The plan is then packed
    into calendar months using the available weekly study hours.
    """
    if role not in ROLES:
        raise ValueError(f"Unknown role '{role}'. Choose from: {', '.join(ROLES)}")
    if hours_per_week <= 0:
        raise ValueError("hours_per_week must be positive")

    known = {s.lower() for s in (current_skills or [])}
    roadmap = Roadmap(role=role)
    todo = []
    for skill, difficulty, project in ROLES[role]:
        if any(k in skill.lower() for k in known):
            roadmap.skipped.append(skill)
        else:
            todo.append((skill, difficulty, project))

    # Weight time by difficulty, scaled to the target duration.
    total_weight = sum(d for _, d, _ in todo) or 1
    month = 1
    for skill, difficulty, project in todo:
        share = difficulty / total_weight
        months_for_skill = max(1, round(share * target_months))
        hours = months_for_skill * 4.33 * hours_per_week
        for i in range(months_for_skill):
            phase = "Learn" if i == 0 else ("Build" if i == months_for_skill - 1 else "Practise")
            roadmap.months.append(RoadmapMonth(
                month=month, skill=skill, project=project,
                study_hours=round(hours / months_for_skill, 1),
                milestone=f"{phase}: {project}" if phase == "Build"
                else f"{phase} {skill} fundamentals",
            ))
            month += 1
        roadmap.total_hours += hours
    roadmap.total_hours = round(roadmap.total_hours)
    return roadmap


def readiness_score(role: str, current_skills) -> float:
    """Percentage of the role's skills already covered."""
    known = {s.lower() for s in current_skills}
    skills = ROLES[role]
    covered = sum(1 for skill, _, _ in skills
                  if any(k in skill.lower() for k in known))
    return round(100 * covered / len(skills), 1)


def print_roadmap(roadmap: Roadmap) -> None:
    print(f"\n=== Career Roadmap: {roadmap.role} ===")
    if roadmap.skipped:
        print("Already known (skipped): " + ", ".join(roadmap.skipped))
    print(f"Total study time: ~{roadmap.total_hours} hours "
          f"over {len(roadmap.months)} months\n")
    for m in roadmap.months:
        print(f"Month {m.month:>2} | {m.skill:<42} | {m.study_hours:>5}h | {m.milestone}")


def demo() -> None:
    print("AI Career Roadmap Generator - demo")
    for role, skills, hours, months in [
        ("AI Engineer", ["Python"], 12, 12),
        ("Web Developer", ["HTML", "JavaScript"], 8, 9),
        ("Data Analyst", [], 6, 8),
    ]:
        print(f"\nReadiness for {role}: {readiness_score(role, skills)}%")
        print_roadmap(build_roadmap(role, skills, hours, months))


if __name__ == "__main__":
    demo()
