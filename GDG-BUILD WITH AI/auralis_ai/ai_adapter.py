from typing import Dict

from .models import Task, Volunteer


class BaseScoringAdapter:
    def score(self, volunteer: Volunteer, task: Task) -> Dict:
        raise NotImplementedError


class FutureAIScoringAdapter(BaseScoringAdapter):
    def score(self, volunteer: Volunteer, task: Task) -> Dict:
        raise NotImplementedError(
            "AI scoring is not implemented yet. Replace this adapter with a Vertex AI or Gemini integration."
        )
