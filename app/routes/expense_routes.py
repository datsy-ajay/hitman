from flask import Blueprint, jsonify, request

from app.services import expense_service

expense_bp = Blueprint("expenses", __name__, url_prefix="/expenses")


def _error(message: str, status: int):
    return jsonify({"error": message}), status


def _id(value: str) -> int:
    parsed = int(value)
    if parsed <= 0:
        raise ValueError
    return parsed


@expense_bp.post("")
def create_expense():
    try:
        return jsonify(expense_service.create_expense(request.get_json(silent=True))), 201
    except ValueError as exc:
        return _error(str(exc), 400)


@expense_bp.get("")
def list_expenses():
    try:
        filters = {key: request.args.get(key) for key in ("title", "category", "start_date", "end_date")}
        return jsonify(expense_service.list_expenses(**filters))
    except ValueError as exc:
        return _error(str(exc), 400)


@expense_bp.get("/total")
def total_expenses():
    try:
        filters = {key: request.args.get(key) for key in ("category", "start_date", "end_date")}
        return jsonify({"total": expense_service.get_total_expenses(**filters)})
    except ValueError as exc:
        return _error(str(exc), 400)


@expense_bp.get("/summary")
def category_summary():
    try:
        filters = {key: request.args.get(key) for key in ("start_date", "end_date")}
        return jsonify(expense_service.get_category_summary(**filters))
    except ValueError as exc:
        return _error(str(exc), 400)


@expense_bp.get("/<expense_id>")
def get_expense(expense_id: str):
    try:
        expense = expense_service.get_expense(_id(expense_id))
    except ValueError:
        return _error("Expense ID must be a positive integer", 400)
    return jsonify(expense) if expense else _error("Expense not found", 404)


@expense_bp.put("/<expense_id>")
def update_expense(expense_id: str):
    try:
        expense = expense_service.update_expense(_id(expense_id), request.get_json(silent=True))
    except ValueError as exc:
        return _error(str(exc), 400)
    return jsonify(expense) if expense else _error("Expense not found", 404)


@expense_bp.delete("/<expense_id>")
def delete_expense(expense_id: str):
    try:
        deleted = expense_service.delete_expense(_id(expense_id))
    except ValueError:
        return _error("Expense ID must be a positive integer", 400)
    return ("", 204) if deleted else _error("Expense not found", 404)
