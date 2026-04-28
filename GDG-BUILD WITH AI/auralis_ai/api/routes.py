from flask import Blueprint, jsonify, request

from auralis_ai.models import Location, Task


def create_api_blueprint(repository, matching_service):
    api = Blueprint("api", __name__, url_prefix="/api")

    @api.post("/volunteers")
    def add_volunteer():
        payload = request.get_json(force=True)
        volunteer = repository.add_volunteer(payload)
        return jsonify(volunteer.to_dict()), 201

    @api.get("/volunteers")
    def list_volunteers():
        return jsonify([volunteer.to_dict() for volunteer in repository.list_volunteers()])

    @api.post("/tasks")
    def add_task():
        payload = request.get_json(force=True)
        task = repository.add_task(payload)
        return jsonify(task.to_dict()), 201

    @api.get("/tasks")
    def list_tasks():
        return jsonify([task.to_dict() for task in repository.list_tasks()])

    @api.get("/tasks/<int:task_id>/matches")
    def get_task_matches(task_id: int):
        task = repository.get_task(task_id)
        if not task:
            return jsonify({"error": "Task not found"}), 404

        matches = matching_service.match(task, repository.list_volunteers())
        return jsonify([match.to_dict() for match in matches])

    @api.get("/forecast/shortages")
    def forecast_shortages():
        forecast = matching_service.forecast_shortages(
            repository.list_tasks(), repository.list_volunteers()
        )
        return jsonify(forecast)

    @api.post("/tasks/reallocate")
    def reallocate_for_new_task():
        payload = request.get_json(force=True)
        new_task = Task(
            id=0,
            required_skills=payload["required_skills"],
            location=Location(**payload["location"]),
            urgency_level=payload.get("urgency_level", 1),
        )
        plan = matching_service.plan_reallocation_for_new_task(
            new_task, repository.list_tasks(), repository.list_volunteers()
        )
        return jsonify(plan)

    return api
