from datetime import datetime
from flask import Flask, render_template, request, redirect
import json

app = Flask(__name__)  # Initialize Flask app

FILE_NAME = "tasks_data.json"  # JSON file used as simple database


# Load tasks from JSON file
def load_tasks():
    try:
        with open(FILE_NAME, "r") as f:
            return json.load(f)
    except:
        return []


# Save tasks to JSON file
def save_tasks(tasks):
    with open(FILE_NAME, "w") as f:
        json.dump(tasks, f, indent=4)


# Process tasks (calculate stats + detect overdue tasks)
def process_tasks(tasks):
    today = datetime.today().date()
    completed = 0

    for t in tasks:
        if t["completed"]:
            completed += 1

        # Check if deadline has passed
        try:
            task_date = datetime.strptime(t["deadline"], "%Y-%m-%d").date()
            if task_date < today and not t["completed"]:
                t["overdue"] = True
            else:
                t["overdue"] = False
        except:
            t["overdue"] = False

    total = len(tasks)
    pending = total - completed

    return tasks, total, completed, pending


# Home route (display all tasks)
@app.route("/")
def home():
    tasks = load_tasks()
    tasks, total, completed, pending = process_tasks(tasks)

    return render_template("index.html",
                           tasks=tasks,
                           total=total,
                           completed=completed,
                           pending=pending,
                           active_page="all")


# Add new task (form submission)
@app.route("/add", methods=["POST"])
def add():
    task = request.form["task"]
    priority = request.form["priority"]
    deadline = request.form["deadline"]

    tasks = load_tasks()

    tasks.append({
        "task": task,
        "priority": priority,
        "deadline": deadline,
        "completed": False
    })

    save_tasks(tasks)
    return redirect("/")


# Delete task using index
@app.route("/delete/<int:index>")
def delete(index):
    tasks = load_tasks()

    if index < len(tasks):
        tasks.pop(index)

    save_tasks(tasks)
    return redirect("/")


# Mark task as completed
@app.route("/complete/<int:index>")
def complete(index):
    tasks = load_tasks()

    if index < len(tasks):
        tasks[index]["completed"] = True

    save_tasks(tasks)
    return redirect("/")


# Filter only high priority tasks
@app.route("/high")
def high():
    tasks = load_tasks()

    high_tasks = []
    for t in tasks:
        if t["priority"] == "High":
            high_tasks.append(t)

    high_tasks, total, completed, pending = process_tasks(high_tasks)

    return render_template("index.html",
                           tasks=high_tasks,
                           total=total,
                           completed=completed,
                           pending=pending,
                           active_page="high")


# Search tasks by keyword
@app.route("/search", methods=["POST"])
def search():
    keyword = request.form["keyword"].lower()
    tasks = load_tasks()

    results = []
    for t in tasks:
        if keyword in t["task"].lower():
            results.append(t)

    results, total, completed, pending = process_tasks(results)

    return render_template("index.html",
                           tasks=results,
                           total=total,
                           completed=completed,
                           pending=pending,
                           active_page="all")


if __name__ == "__main__":
    app.run(debug=True)  # Run app in debug mode