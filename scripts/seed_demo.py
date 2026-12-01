"""Seed a dedicated WhadoPro demo database with fictional project data."""

import os

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

url = os.environ.get("WHADOPRO_DATABASE_URL", "")
if (
    os.environ.get("WHADOPRO_DEMO") != "1"
    or not url
    or not (make_url(url).database or "").endswith("_demo")
):
    raise SystemExit("Set WHADOPRO_DEMO=1 and use a dedicated database ending in _demo.")

engine = create_engine(url)

with engine.begin() as connection:
    existing = connection.execute(
        text("SELECT id FROM member WHERE email = :email"),
        {"email": "owner@demo.example.test"},
    ).scalar_one_or_none()
    if existing is not None:
        print("Demo account already exists; leaving data unchanged.")
    else:
        users = [
            ("Alex Demo", "owner@demo.example.test"),
            ("Raka Demo", "raka@demo.example.test"),
            ("Nina Demo", "nina@demo.example.test"),
        ]
        user_ids = []
        for name, email in users:
            row = connection.execute(
                text("INSERT INTO member (name, email, password) VALUES (:name, :email, :password)"),
                {"name": name, "email": email, "password": "local-demo-only"},
            )
            user_ids.append(row.lastrowid)

        projects = [
            ("Website Launch", "Plan and deliver a new product website."),
            ("Mobile App Planning", "Coordinate the next mobile release."),
            ("Design System", "Document reusable interface components."),
        ]
        statuses = ("todo", "doing", "review", "done")
        task_titles = (
            "Collect requirements",
            "Build the first iteration",
            "Review changes",
            "Publish project brief",
        )
        for index, (title, description) in enumerate(projects):
            project = connection.execute(
                text("INSERT INTO project (title, description, user_id) VALUES (:title, :description, :owner)"),
                {"title": title, "description": description, "owner": user_ids[0]},
            )
            for number, status in enumerate(statuses):
                task = connection.execute(
                    text("INSERT INTO task (title, description, date, status, project_id) "
                         "VALUES (:title, :description, :date, :status, :project_id)"),
                    {
                        "title": task_titles[number],
                        "description": f"{title}: fictional task for the demo.",
                        "date": "2026-12-10",
                        "status": status,
                        "project_id": project.lastrowid,
                    },
                )
                connection.execute(
                    text("INSERT INTO task_member (task_id, member_id) VALUES (:task_id, :member_id)"),
                    {"task_id": task.lastrowid, "member_id": user_ids[(index + number) % len(user_ids)]},
                )
        print("Created fictional users, projects, tasks, and assignments.")
