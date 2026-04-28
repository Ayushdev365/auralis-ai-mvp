from typing import Dict, List, Optional

from .models import Location, Task, Volunteer


class InMemoryRepository:
    def __init__(self) -> None:
        self._volunteers: Dict[int, Volunteer] = {}
        self._tasks: Dict[int, Task] = {}
        self._next_volunteer_id = 1
        self._next_task_id = 1

    def add_volunteer(self, payload: Dict) -> Volunteer:
        volunteer = Volunteer(
            id=self._next_volunteer_id,
            skills=payload["skills"],
            location=Location(**payload["location"]),
            availability=payload.get("availability", True),
        )
        self._volunteers[volunteer.id] = volunteer
        self._next_volunteer_id += 1
        return volunteer

    def list_volunteers(self) -> List[Volunteer]:
        return list(self._volunteers.values())

    def add_task(self, payload: Dict) -> Task:
        task = Task(
            id=self._next_task_id,
            required_skills=payload["required_skills"],
            location=Location(**payload["location"]),
            urgency_level=payload.get("urgency_level", 1),
        )
        self._tasks[task.id] = task
        self._next_task_id += 1
        return task

    def list_tasks(self) -> List[Task]:
        return list(self._tasks.values())

    def get_task(self, task_id: int) -> Optional[Task]:
        return self._tasks.get(task_id)
