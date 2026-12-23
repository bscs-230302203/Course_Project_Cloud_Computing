from flask import Flask, render_template, request, redirect, url_for, jsonify
import os, datetime

app = Flask(__name__)

TASKS = [
    {"id": 1, "title": "Complete Step 1", "done": False, "created": "2026-01-01"},
    {"id": 2, "title": "Create GitHub repo", "done": False, "created": "2026-01-01"},
]
NEXT_ID = 3

# Module 1: task list
@app.route("/")
def index():
    return render_template("index.html", tasks=TASKS)

# Module 2: create task
@app.route("/tasks/add", methods=["POST"])
def add_task():
    global NEXT_ID
    title = request.form.get("title", "").strip()
    if title:
        TASKS.append({"id": NEXT_ID, "title": title, "done": False,
                      "created": datetime.date.today().isoformat()})
        NEXT_ID += 1
    return redirect(url_for("index"))

# Module 3: toggle / delete
@app.route("/tasks/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id):
    for t in TASKS:
        if t["id"] == task_id:
            t["done"] = not t["done"]
            break
    return redirect(url_for("index"))

@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    global TASKS
    TASKS = [t for t in TASKS if t["id"] != task_id]
    return redirect(url_for("index"))

# API endpoints for pipeline verification and tests
@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "time": datetime.datetime.utcnow().isoformat()})

@app.route("/api/tasks")
def api_tasks():
    return jsonify(TASKS)

@app.route("/api/version")
def version():
    return jsonify({"version": os.environ.get("APP_VERSION", "1.0.0")})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)