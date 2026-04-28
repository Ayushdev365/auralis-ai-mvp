from collections import Counter
from typing import Dict, List, Optional

from auralis_ai.ai_adapter import BaseScoringAdapter
from auralis_ai.engine.scoring import deterministic_score
from auralis_ai.models import MatchResult, Task, TaskAssignment, Volunteer


class DeterministicScoringAdapter(BaseScoringAdapter):
    def score(self, volunteer: Volunteer, task: Task):
        return deterministic_score(volunteer, task)


class MatchingService:
    def __init__(self, scoring_adapter: Optional[BaseScoringAdapter] = None) -> None:
        self.scoring_adapter = scoring_adapter or DeterministicScoringAdapter()

    def match(self, task: Task, volunteers: List[Volunteer]) -> List[MatchResult]:
        results: List[MatchResult] = []

        for volunteer in volunteers:
            score = self.scoring_adapter.score(volunteer, task)
            results.append(
                MatchResult(
                    volunteer_id=volunteer.id,
                    task_id=task.id,
                    total_score=score["total_score"],
                    skill_score=score["skill_score"],
                    distance_score=score["distance_score"],
                    urgency_multiplier=score["urgency_multiplier"],
                    distance_km=score["distance_km"],
                    matched_skills=score["matched_skills"],
                )
            )

        return sorted(results, key=lambda item: item.total_score, reverse=True)

    def build_allocation_plan(
        self, tasks: List[Task], volunteers: List[Volunteer]
    ) -> Dict[str, List[Dict]]:
        ranked_tasks = sorted(tasks, key=lambda task: task.urgency_level, reverse=True)
        available_volunteers = {
            volunteer.id: volunteer for volunteer in volunteers if volunteer.availability
        }
        assignments: List[TaskAssignment] = []
        unfilled_task_ids: List[int] = []

        for task in ranked_tasks:
            candidate_pool = list(available_volunteers.values())
            if not candidate_pool:
                unfilled_task_ids.append(task.id)
                continue

            matches = self.match(task, candidate_pool)
            best_match = matches[0]

            if best_match.skill_score == 0:
                unfilled_task_ids.append(task.id)
                continue

            assignments.append(
                TaskAssignment(
                    task_id=task.id,
                    volunteer_id=best_match.volunteer_id,
                    score=best_match.total_score,
                )
            )
            available_volunteers.pop(best_match.volunteer_id, None)

        return {
            "assignments": [assignment.to_dict() for assignment in assignments],
            "unfilled_task_ids": unfilled_task_ids,
        }

    def forecast_shortages(self, tasks: List[Task], volunteers: List[Volunteer]) -> Dict:
        projected_demand = Counter()
        available_supply = Counter()

        for task in tasks:
            demand_weight = max(1, task.urgency_level)
            for skill in task.required_skills:
                projected_demand[skill.lower()] += demand_weight

        for volunteer in volunteers:
            if not volunteer.availability:
                continue
            for skill in volunteer.skills:
                available_supply[skill.lower()] += 1

        shortages = []
        for skill, demand in projected_demand.items():
            supply = available_supply.get(skill, 0)
            if demand > supply:
                shortages.append(
                    {
                        "skill": skill,
                        "projected_demand": demand,
                        "available_supply": supply,
                        "shortage_gap": demand - supply,
                    }
                )

        shortages.sort(key=lambda item: item["shortage_gap"], reverse=True)
        return {
            "projected_demand": dict(projected_demand),
            "available_supply": dict(available_supply),
            "shortages": shortages,
        }

    def plan_reallocation_for_new_task(
        self, new_task: Task, existing_tasks: List[Task], volunteers: List[Volunteer]
    ) -> Dict:
        current_plan = self.build_allocation_plan(existing_tasks, volunteers)
        updated_tasks = existing_tasks + [new_task]
        updated_plan = self.build_allocation_plan(updated_tasks, volunteers)

        current_by_volunteer = {
            assignment["volunteer_id"]: assignment["task_id"]
            for assignment in current_plan["assignments"]
        }
        updated_by_volunteer = {
            assignment["volunteer_id"]: assignment["task_id"]
            for assignment in updated_plan["assignments"]
        }

        reassignments = []
        for volunteer_id, new_task_id in updated_by_volunteer.items():
            old_task_id = current_by_volunteer.get(volunteer_id)
            if old_task_id and old_task_id != new_task_id:
                reassignments.append(
                    {
                        "volunteer_id": volunteer_id,
                        "from_task_id": old_task_id,
                        "to_task_id": new_task_id,
                    }
                )

        return {
            "current_plan": current_plan,
            "updated_plan": updated_plan,
            "reassignments": reassignments,
            "new_task_id": new_task.id,
        }
