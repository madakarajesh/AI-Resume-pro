def skill_based_score(skills_found, required_skills):

    if not required_skills:
        return 0

    skills_found_set = set(s.lower() for s in skills_found)

    matched = 0

    for skill in required_skills:
        if skill.lower() in skills_found_set:
            matched += 1

    return (matched / len(required_skills)) * 100