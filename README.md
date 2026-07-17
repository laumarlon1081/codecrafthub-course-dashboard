# CodeCraftHub - Course Dashboard

A simple CRUD dashboard for the CodeCraftHub learning platform. Built as a single HTML file with vanilla JavaScript and CSS, connected to a Python/Flask backend.

## Overview

This dashboard lets you manage the courses you're tracking in CodeCraftHub: add new ones, view them all, edit their details, and remove the ones you're done with. It was generated using AI-assisted tooling (Bolt.diy) as part of a final project combining GenAI-assisted backend and frontend development.

## Features

- View all courses in a clean table layout
- Add new courses with name, description, target date, and status
- Edit existing courses
- Delete courses
- Loading states and error handling for all API calls
- Responsive layout for mobile devices

## Files

```
codecrafthub-course-dashboard/
├── app.py                      # Flask REST API backend
├── codecrafthub-dashboard.html # Single-file frontend dashboard
├── courses.json                # JSON file storage (auto-created)
├── requirements.txt            # Python dependencies
└── .gitignore
```

## Backend endpoints

| Method | Endpoint              | Description          |
|--------|------------------------|----------------------|
| GET    | /api/courses           | Get all courses      |
| GET    | /api/courses/{id}      | Get a single course   |
| POST   | /api/courses           | Create a new course   |
| PUT    | /api/courses/{id}      | Update a course (all fields required) |
| DELETE | /api/courses/{id}      | Delete a course       |

## Running it locally

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Start the backend:
   ```
   python app.py
   ```
   The API will run at `http://localhost:5000`.
3. Open `codecrafthub-dashboard.html` with a local server (for example, VS Code's Live Server extension). Opening it directly as a file won't work correctly because the browser blocks some requests from `file://` origins.
4. If the dashboard and backend end up on different origins (for example, in a cloud IDE where each service gets its own proxy URL), update the `API_BASE` constant near the top of the JavaScript in `codecrafthub-dashboard.html` to point to your backend's actual URL, and make sure `flask-cors` is installed and enabled in `app.py`.

## Notes

- Course status must be one of: `Not Started`, `In Progress`, `Completed`.
- Dates must be in `YYYY-MM-DD` format.
- The `PUT` endpoint requires all four fields (`name`, `description`, `target_date`, `status`) on every update, it does not support partial updates.

## Built with

- Python / Flask (backend)
- HTML, CSS, vanilla JavaScript (frontend)
- Bolt.diy (AI-assisted UI generation)
