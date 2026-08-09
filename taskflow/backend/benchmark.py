"""
Benchmarks insertion_sort_count / binary_search_count / linear_search_count
against the app's real task data (falling back to synthetic data shaped
like real tasks if the DB doesn't have enough seeded rows yet).

Usage:
    python3 seed.py 3000   # seed the DB first (only needs to be run once
                            # for the largest size — smaller sizes below
                            # just read a prefix of the seeded rows)
    python3 benchmark.py
"""
import copy
import random
import string

import models
from algorithms_count import binary_search_count, insertion_sort_count, linear_search_count
from database import SessionLocal

SIZES = [10, 500, 3000]


def make_synthetic(n):
    priorities = ["low", "medium", "high"]
    records = []
    for i in range(n):
        records.append(
            {
                "id": i,
                "title": "Task " + "".join(random.choices(string.ascii_lowercase, k=6)),
                "priority": random.choice(priorities),
                "due_date": random.choice([None, "next friday", "tomorrow"]),
            }
        )
    return records


def load_from_db(n):
    db = SessionLocal()
    try:
        tasks = db.query(models.Task).limit(n).all()
        return [
            {"id": t.id, "title": t.title, "priority": t.priority, "due_date": t.due_date}
            for t in tasks
        ]
    finally:
        db.close()


def run_benchmark():
    rank = {"low": 1, "medium": 2, "high": 3}

    for n in SIZES:
        records = load_from_db(n)
        source = "real DB rows"
        if len(records) < n:
            records = make_synthetic(n)
            source = "synthetic (same fields as real tasks)"

        # Sort benchmark: by priority rank, exactly as GET /tasks?sort=priority does.
        sortable = [{"id": r["id"], "priority_rank": rank[r["priority"]]} for r in records]
        insertion_comparisons = insertion_sort_count(sortable, "priority_rank")

        # Search benchmark: exact-title lookup, exactly as GET /tasks/search does.
        title_index = [{"id": r["id"], "title": r["title"]} for r in records]
        sorted_titles = copy.deepcopy(title_index)
        insertion_sort_count(sorted_titles, "title")
        target_title = sorted_titles[len(sorted_titles) // 2]["title"] if sorted_titles else None

        if target_title:
            binary_result = binary_search_count(sorted_titles, target_title, "title")
            linear_result = linear_search_count(title_index, target_title, "title")
        else:
            binary_result = {"comparison_count": 0}
            linear_result = {"comparison_count": 0}

        print(
            f"n={n:>5} ({source}): "
            f"insertion_sort={insertion_comparisons} comparisons, "
            f"binary_search={binary_result['comparison_count']} comparisons, "
            f"linear_search={linear_result['comparison_count']} comparisons"
        )


if __name__ == "__main__":
    run_benchmark()
