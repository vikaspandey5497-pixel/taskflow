"""
Seed the database with a realistic user/project and N tasks, for use by
benchmark.py. Wipes existing data first so each run is a clean snapshot.

Usage: python3 seed.py 3000
"""
import argparse
import random
import string

import models
from database import Base, SessionLocal, engine

Base.metadata.create_all(bind=engine)

PRIORITIES = ["low", "medium", "high"]
DUE_DATES = [None, "next friday", "tomorrow", "today", "2026-09-01"]
WORDS = ["Fix", "Update", "Review", "Deploy", "Write", "Refactor", "Test", "Design", "Investigate", "Clean up"]


def random_title():
    prefix = " ".join(random.choice(WORDS) for _ in range(2))
    suffix = "".join(random.choices(string.ascii_lowercase, k=5))
    return f"{prefix} #{suffix}"


def seed(n_tasks: int):
    db = SessionLocal()
    try:
        db.query(models.Task).delete()
        db.query(models.Project).delete()
        db.query(models.User).delete()
        db.commit()

        user = models.User(name="Seed User", email="seed@taskflow.dev")
        db.add(user)
        db.commit()
        db.refresh(user)

        project = models.Project(name="Seed Project", owner_id=user.id)
        db.add(project)
        db.commit()
        db.refresh(project)

        for _ in range(n_tasks):
            db.add(
                models.Task(
                    title=random_title(),
                    priority=random.choice(PRIORITIES),
                    due_date=random.choice(DUE_DATES),
                    status=random.choice(["pending", "in_progress", "done"]),
                    project_id=project.id,
                )
            )
        db.commit()
        print(f"Seeded {n_tasks} tasks into project id={project.id}")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("n", type=int, help="number of tasks to seed")
    args = parser.parse_args()
    seed(args.n)
