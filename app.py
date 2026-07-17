# app.py
# A beginner-friendly Flask REST API for managing "CodeCraftHub" courses
# Features:
# - CRUD operations at /api/courses and /api/courses/<id>
# - JSON file storage: courses.json (auto-created if missing)
# - Each course has: id, name, description, target_date, status, created_at
# - Basic validation and helpful error messages

from flask import Flask, request, jsonify
import json
import os
import threading
from datetime import datetime
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Storage configuration
DATA_FILE = "courses.json"  # JSON file to store courses
LOCK = threading.Lock()     # Simple thread lock to prevent race conditions on file writes

# Allowed status values
ALLOWED_STATUSES = {"Not Started", "In Progress", "Completed"}

def ensure_storage():
    """
    Ensure the JSON storage file exists.
    If it doesn't, create it with an empty list [].
    """
    if not os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "w") as f:
                json.dump([], f)
        except Exception as e:
            raise RuntimeError(f"Failed to create storage file: {e}")

def load_courses():
    """
    Load and return the list of courses from the JSON file.
    If the file is empty or corrupted, return an empty list.
    """
    ensure_storage()
    try:
        with LOCK:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                else:
                    return []
    except json.JSONDecodeError:
        return []
    except FileNotFoundError:
        ensure_storage()
        return []
    except Exception as e:
        raise RuntimeError(f"Error reading storage: {e}")

def save_courses(courses):
    """
    Save the list of courses back to the JSON file.
    """
    try:
        with LOCK:
            with open(DATA_FILE, "w") as f:
                json.dump(courses, f, indent=2)
    except Exception as e:
        raise RuntimeError(f"Error writing storage: {e}")

def find_course_by_id(courses, course_id):
    """
    Helper to find a course by its id (integer comparison).
    Returns the course dict or None if not found.
    """
    try:
        cid = int(course_id)
    except (ValueError, TypeError):
        return None
    for c in courses:
        if int(c.get("id", -1)) == cid:
            return c
    return None

def validate_date(date_str):
    """
    Validate date string is in YYYY-MM-DD format.
    """
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except Exception:
        return False

def validate_course_payload(payload, require_all=True):
    """
    Validate the course payload.
    If require_all is True, enforce all required fields are present.
    Returns a list of error messages (empty if valid).
    """
    errors = []
    if not payload or not isinstance(payload, dict):
        errors.append("Invalid JSON payload.")
        return errors

    required_fields = ["name", "description", "target_date", "status"]
    if require_all:
        for field in required_fields:
            if field not in payload:
                errors.append(f"Missing required field: {field}")

    if "name" in payload and not isinstance(payload["name"], str):
        errors.append("name must be a string")

    if "description" in payload and not isinstance(payload["description"], str):
        errors.append("description must be a string")

    if "target_date" in payload:
        if not isinstance(payload["target_date"], str) or not validate_date(payload["target_date"]):
            errors.append("target_date must be a string in YYYY-MM-DD format")

    if "status" in payload:
        if payload["status"] not in ALLOWED_STATUSES:
            errors.append("status must be one of: Not Started, In Progress, Completed")

    return errors

@app.route("/api/courses", methods=["POST"])
def create_course():
    """
    Create a new course.
    Expects JSON body with: name, description, target_date, status
    Automatically assigns an integer id starting from 1 and a created_at timestamp.
    """
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "Invalid JSON"}), 400

    errors = validate_course_payload(payload, require_all=True)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        courses = load_courses()

        max_id = max((c.get("id", 0) for c in courses if isinstance(c.get("id", 0), int)), default=0)
        next_id = max_id + 1

        new_course = {
            "id": next_id,
            "name": payload["name"],
            "description": payload["description"],
            "target_date": payload["target_date"],
            "status": payload["status"],
            "created_at": datetime.utcnow().isoformat() + "Z",
        }

        courses.append(new_course)
        save_courses(courses)

        return jsonify(new_course), 201
    except Exception as e:
        return jsonify({"error": f"Failed to create course: {e}"}), 500

@app.route("/api/courses", methods=["GET"])
def get_all_courses():
    """
    Retrieve all courses.
    """
    try:
        courses = load_courses()
        return jsonify(courses)
    except Exception as e:
        return jsonify({"error": f"Failed to read courses: {e}"}), 500

@app.route("/api/courses/<course_id>", methods=["GET"])
def get_course(course_id):
    """
    Retrieve a single course by id.
    """
    try:
        courses = load_courses()
        course = find_course_by_id(courses, course_id)
        if course is None:
            return jsonify({"error": "Course not found"}), 404
        return jsonify(course)
    except Exception as e:
        return jsonify({"error": f"Failed to read course: {e}"}), 500

@app.route("/api/courses/<course_id>", methods=["PUT"])
def update_course(course_id):
    """
    Update an existing course (full update).
    Requires all fields to be present in the payload.
    """
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "Invalid JSON"}), 400

    errors = validate_course_payload(payload, require_all=True)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        courses = load_courses()
        course = find_course_by_id(courses, course_id)
        if course is None:
            return jsonify({"error": "Course not found"}), 404

        course.update({
            "name": payload["name"],
            "description": payload["description"],
            "target_date": payload["target_date"],
            "status": payload["status"],
        })

        save_courses(courses)
        return jsonify(course)
    except Exception as e:
        return jsonify({"error": f"Failed to update course: {e}"}), 500

@app.route("/api/courses/<course_id>", methods=["DELETE"])
def delete_course(course_id):
    """
    Delete a course by id.
    """
    try:
        courses = load_courses()
        course = find_course_by_id(courses, course_id)
        if course is None:
            return jsonify({"error": "Course not found"}), 404

        courses = [c for c in courses if int(c.get("id", -1)) != int(course_id)]
        save_courses(courses)
        return jsonify({"message": "Course deleted"})
    except Exception as e:
        return jsonify({"error": f"Failed to delete course: {e}"}), 500

if __name__ == "__main__":
    try:
        ensure_storage()
    except Exception as e:
        print(f"Error initializing storage: {e}")
        raise

    app.run(debug=True, host='0.0.0.0', port=5000)