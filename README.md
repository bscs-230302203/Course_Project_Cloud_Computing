# Task Management System

A Flask-based task manager deployed to Microsoft Azure through two independent
CI/CD pipelines: Jenkins and GitHub Actions.

## Features
- Task list
- Create task
- Toggle complete / delete task
- REST API: `/api/health`, `/api/tasks`, `/api/version`

## Tech Stack
Python 3.11, Flask, Pytest, Docker, Jenkins, GitHub Actions, Azure App Service

## Run Locally
```bash
pip install -r requirements.txt
python app.py
# http://localhost:5000