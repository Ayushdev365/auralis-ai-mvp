from dataclasses import asdict, dataclass, field
from typing import Dict, List


@dataclass
class Location:
    lat: float
    lng: float

    def to_dict(self) -> Dict[str, float]:
        return asdict(self)


@dataclass
class Volunteer:
    id: int
    skills: List[str]
    location: Location
    availability: bool = True

    def to_dict(self) -> Dict:
        data = asdict(self)
        data["location"] = self.location.to_dict()
        return data


@dataclass
class Task:
    id: int
    required_skills: List[str]
    location: Location
    urgency_level: int = 1

    def to_dict(self) -> Dict:
        data = asdict(self)
        data["location"] = self.location.to_dict()
        return data


@dataclass
class MatchResult:
    volunteer_id: int
    task_id: int
    total_score: float
    skill_score: float
    distance_score: float
    urgency_multiplier: float
    distance_km: float
    matched_skills: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class TaskAssignment:
    task_id: int
    volunteer_id: int
    score: float

    def to_dict(self) -> Dict:
        return asdict(self)
