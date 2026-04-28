from auralis_ai.repository import InMemoryRepository


def seed_repository(repository: InMemoryRepository) -> None:
    if repository.list_volunteers() or repository.list_tasks():
        return

    volunteers = [
        {
            "skills": ["medical", "triage", "first-aid"],
            "location": {"lat": 28.6139, "lng": 77.2090},
            "availability": True,
        },
        {
            "skills": ["logistics", "driving", "coordination"],
            "location": {"lat": 28.7041, "lng": 77.1025},
            "availability": True,
        },
        {
            "skills": ["food-distribution", "logistics"],
            "location": {"lat": 28.5355, "lng": 77.3910},
            "availability": True,
        },
        {
            "skills": ["medical"],
            "location": {"lat": 19.0760, "lng": 72.8777},
            "availability": True,
        },
        {
            "skills": ["translation", "community-outreach"],
            "location": {"lat": 28.4595, "lng": 77.0266},
            "availability": False,
        },
    ]

    tasks = [
        {
            "required_skills": ["medical", "triage"],
            "location": {"lat": 28.6145, "lng": 77.1995},
            "urgency_level": 5,
        },
        {
            "required_skills": ["logistics"],
            "location": {"lat": 28.7045, "lng": 77.1100},
            "urgency_level": 4,
        },
        {
            "required_skills": ["community-outreach"],
            "location": {"lat": 28.4089, "lng": 77.3178},
            "urgency_level": 2,
        },
    ]

    for volunteer in volunteers:
        repository.add_volunteer(volunteer)

    for task in tasks:
        repository.add_task(task)
