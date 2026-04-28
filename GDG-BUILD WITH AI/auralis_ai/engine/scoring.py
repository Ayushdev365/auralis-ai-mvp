import math
from typing import Dict, List, Tuple

from auralis_ai.models import Location, Task, Volunteer


def haversine_km(origin: Location, destination: Location) -> float:
    radius_km = 6371.0

    lat1 = math.radians(origin.lat)
    lon1 = math.radians(origin.lng)
    lat2 = math.radians(destination.lat)
    lon2 = math.radians(destination.lng)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius_km * c


def compute_skill_score(volunteer: Volunteer, task: Task) -> Tuple[float, List[str]]:
    required = {skill.lower() for skill in task.required_skills}
    available = {skill.lower() for skill in volunteer.skills}
    matched = sorted(required & available)

    if not required:
        return 0.0, matched

    return len(matched) / len(required), matched


def compute_distance_score(volunteer: Volunteer, task: Task) -> Tuple[float, float]:
    distance_km = haversine_km(volunteer.location, task.location)
    distance_score = 1 / (1 + distance_km)
    return distance_score, distance_km


def urgency_multiplier(urgency_level: int) -> float:
    normalized = max(1, min(5, urgency_level))
    return 1 + (normalized * 0.1)


def deterministic_score(volunteer: Volunteer, task: Task) -> Dict:
    skill_score, matched_skills = compute_skill_score(volunteer, task)
    distance_score, distance_km = compute_distance_score(volunteer, task)
    urgency = urgency_multiplier(task.urgency_level)
    availability_bonus = 1.0 if volunteer.availability else 0.0

    base_score = (skill_score * 0.7) + (distance_score * 0.2) + (availability_bonus * 0.1)
    total_score = base_score * urgency

    return {
        "total_score": round(total_score, 4),
        "skill_score": round(skill_score, 4),
        "distance_score": round(distance_score, 4),
        "urgency_multiplier": round(urgency, 4),
        "distance_km": round(distance_km, 2),
        "matched_skills": matched_skills,
    }
