import unittest

from auralis_ai.models import Location, Task
from auralis_ai.repository import InMemoryRepository
from auralis_ai.services.matching_service import MatchingService
from sample_data import seed_repository


class MatchingTests(unittest.TestCase):
    def setUp(self):
        self.repository = InMemoryRepository()
        seed_repository(self.repository)
        self.matching_service = MatchingService()

    def test_skill_matches_are_prioritized(self):
        task = self.repository.get_task(1)
        matches = self.matching_service.match(task, self.repository.list_volunteers())

        self.assertEqual(matches[0].volunteer_id, 1)
        self.assertGreater(matches[0].skill_score, matches[1].skill_score)

    def test_closer_volunteers_rank_higher_when_skills_match(self):
        task = self.repository.get_task(2)
        matches = self.matching_service.match(task, self.repository.list_volunteers())

        self.assertEqual(matches[0].volunteer_id, 2)
        self.assertLess(matches[0].distance_km, matches[1].distance_km)

    def test_higher_urgency_tasks_receive_stronger_weighting(self):
        high_urgency_task = self.repository.get_task(1)
        low_urgency_task = self.repository.get_task(3)

        volunteer = self.repository.list_volunteers()[0]
        high_score = self.matching_service.scoring_adapter.score(volunteer, high_urgency_task)
        low_score = self.matching_service.scoring_adapter.score(volunteer, low_urgency_task)

        self.assertGreater(
            high_score["urgency_multiplier"],
            low_score["urgency_multiplier"],
        )

    def test_forecast_shortages_flags_overdemanded_skills(self):
        forecast = self.matching_service.forecast_shortages(
            self.repository.list_tasks(), self.repository.list_volunteers()
        )

        skills_with_shortage = {item["skill"] for item in forecast["shortages"]}
        self.assertIn("medical", skills_with_shortage)
        self.assertIn("triage", skills_with_shortage)

    def test_high_urgency_task_can_trigger_reallocation(self):
        existing_tasks = [
            Task(
                id=91,
                required_skills=["logistics"],
                location=Location(lat=28.7041, lng=77.1025),
                urgency_level=2,
            )
        ]
        new_task = Task(
            id=99,
            required_skills=["logistics"],
            location=Location(lat=28.7045, lng=77.1100),
            urgency_level=5,
        )
        volunteers = self.repository.list_volunteers()

        plan = self.matching_service.plan_reallocation_for_new_task(
            new_task,
            existing_tasks,
            volunteers,
        )

        self.assertEqual(plan["current_plan"]["assignments"][0]["task_id"], 91)
        self.assertEqual(plan["updated_plan"]["assignments"][0]["task_id"], 99)
        self.assertEqual(plan["updated_plan"]["assignments"][0]["volunteer_id"], 2)
        self.assertEqual(plan["reassignments"][0]["from_task_id"], 91)
        self.assertEqual(plan["reassignments"][0]["to_task_id"], 99)


if __name__ == "__main__":
    unittest.main()
