"""
Automated checks for the sorting/search algorithms, using plain if/else
statements (no assert/pytest/unittest). Prints one PASS/FAIL line per case
and always completes normally.

Usage: python3 check_algorithms.py
"""
from algorithms import binary_search, insertion_sort
from algorithms_count import binary_search_count, insertion_sort_count, linear_search_count


def check(case_name, result, expected):
    if result == expected:
        print(f"PASS: {case_name}")
    else:
        print(f"FAIL: {case_name} — expected {expected}, got {result}")


def run_checks():
    # 1. insertion_sort on an empty list
    records = []
    insertion_sort(records, "val")
    check("insertion_sort empty list", records, [])

    # 2. insertion_sort on a single-element list
    records = [{"val": 5}]
    insertion_sort(records, "val")
    check("insertion_sort single element", records, [{"val": 5}])

    # 3. binary_search: first, last, middle of a sorted distinct list
    sorted_list = [{"val": 1}, {"val": 3}, {"val": 5}, {"val": 7}, {"val": 9}]
    check("binary_search first index", binary_search(sorted_list, 1, "val"), 0)
    check("binary_search last index", binary_search(sorted_list, 9, "val"), 4)
    check("binary_search middle index", binary_search(sorted_list, 5, "val"), 2)

    # 4. binary_search not-found case
    check("binary_search not found", binary_search(sorted_list, 4, "val"), -1)

    # 5. insertion_sort_count: correctness + return type/value
    records = [{"val": 3}, {"val": 1}, {"val": 2}]
    count = insertion_sort_count(records, "val")
    check(
        "insertion_sort_count sorts correctly",
        records,
        [{"val": 1}, {"val": 2}, {"val": 3}],
    )
    if isinstance(count, int) and count > 0:
        print("PASS: insertion_sort_count returns positive int")
    else:
        print(f"FAIL: insertion_sort_count returns positive int — expected int > 0, got {count}")

    # 6. binary_search_count on a sorted list, value present at a known index
    sorted_list2 = [{"val": 10}, {"val": 20}, {"val": 30}, {"val": 40}]
    result = binary_search_count(sorted_list2, 30, "val")
    if result["index"] == 2 and isinstance(result["comparison_count"], int) and result["comparison_count"] > 0:
        print("PASS: binary_search_count present value")
    else:
        print(
            f"FAIL: binary_search_count present value — expected index 2 with "
            f"positive comparison_count, got {result}"
        )

    # 7. linear_search_count on a list, absent value
    records2 = [{"val": 1}, {"val": 2}, {"val": 3}, {"val": 4}]
    result2 = linear_search_count(records2, 99, "val")
    if result2["index"] == -1 and result2["comparison_count"] == len(records2):
        print("PASS: linear_search_count absent value")
    else:
        print(
            f"FAIL: linear_search_count absent value — expected index -1 and "
            f"comparison_count {len(records2)}, got {result2}"
        )


if __name__ == "__main__":
    run_checks()
