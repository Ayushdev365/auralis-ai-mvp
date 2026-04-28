from pathlib import Path

from flask import Flask, render_template, send_file

from auralis_ai.api.routes import create_api_blueprint
from auralis_ai.repository import InMemoryRepository
from auralis_ai.services.matching_service import MatchingService
from sample_data import seed_repository


def create_app():
    app = Flask(__name__)
    repository = InMemoryRepository()
    matching_service = MatchingService()
    seed_repository(repository)

    app.config["repository"] = repository
    app.config["matching_service"] = matching_service
    app.register_blueprint(create_api_blueprint(repository, matching_service))

    @app.get("/")
    def landing_page():
        project_root = Path(__file__).resolve().parent.parent
        return send_file(project_root / "index.html")

    @app.get("/dashboard")
    def dashboard():
        task_cards = []
        for task in repository.list_tasks():
            matches = matching_service.match(task, repository.list_volunteers())
            task_cards.append({"task": task, "matches": matches})
        return render_template("dashboard.html", task_cards=task_cards)

    return app
