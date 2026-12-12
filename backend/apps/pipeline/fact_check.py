import re


def profile_fact_strings(profile):
    values = []

    def collect(value):
        if isinstance(value, str):
            if value.strip():
                values.append(value.strip())
        elif isinstance(value, dict):
            for nested in value.values():
                collect(nested)
        elif isinstance(value, (list, tuple)):
            for nested in value:
                collect(nested)

    for field in ("name", "email", "phone", "location", "summary", "experience",
                  "skills", "projects", "education"):
        collect(getattr(profile, field, None))
    return values


def validate_cv_facts(facts, profile):
    source_values = set(profile_fact_strings(profile))
    problems = []
    expected = {
        "summary": str,
        "skills": list,
        "experience": list,
        "projects": list,
        "education": list,
    }
    for field, expected_type in expected.items():
        value = facts.get(field)
        if not isinstance(value, expected_type):
            problems.append(f"{field} must be {expected_type.__name__}.")
            continue
        values = [value] if isinstance(value, str) else value
        for item in values:
            if not isinstance(item, str):
                problems.append(f"{field} contains a non-text fact.")
            elif item.strip() and item.strip() not in source_values:
                problems.append(f"Unverified {field} fact: {item.strip()}")
    return problems


def render_cv(facts, profile):
    sections = [profile.name]
    contacts = [profile.email, profile.phone, profile.location]
    sections.append(" | ".join(value for value in contacts if value))
    if facts.get("summary"):
        sections.extend(["", "Professional Summary", facts["summary"]])
    for label, field in (
        ("Skills", "skills"),
        ("Experience", "experience"),
        ("Projects", "projects"),
        ("Education", "education"),
    ):
        entries = facts.get(field) or []
        if entries:
            sections.extend(["", label, *[f"- {entry}" for entry in entries]])
    return "\n".join(sections).strip()


def fact_check_cv(cv_text, profile):
    source = "\n".join(profile_fact_strings(profile))
    source_numbers = set(re.findall(r"\b\d+(?:[.,]\d+)*%?\b", source))
    cv_numbers = set(re.findall(r"\b\d+(?:[.,]\d+)*%?\b", cv_text or ""))
    return [f"Unverified number in CV: {number}" for number in sorted(cv_numbers - source_numbers)]
