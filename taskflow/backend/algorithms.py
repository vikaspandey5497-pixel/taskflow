"""
Hand-rolled sorting and searching used by the /tasks?sort= and
/tasks/search endpoints. Never Python's built-in sorted()/list.sort().

Not-found convention: functions return -1 when no match exists.
"""


def insertion_sort(records, key):
    """
    Sort a list of dicts in place, ascending by record[key].

    Standard insertion sort: starting from the second element, compare
    against previous elements and shift them right until the current
    element's correct position is found.
    """
    for i in range(1, len(records)):
        current = records[i]
        current_val = current[key]
        j = i - 1
        while j >= 0 and records[j][key] > current_val:
            records[j + 1] = records[j]
            j -= 1
        records[j + 1] = current


def binary_search(sorted_records, target_value, key):
    """
    Return the index of a record whose record[key] == target_value in a
    list already sorted ascending by key, or -1 if no such record exists.
    """
    low, high = 0, len(sorted_records) - 1
    while low <= high:
        mid = (low + high) // 2
        mid_val = sorted_records[mid][key]
        if mid_val == target_value:
            return mid
        elif mid_val < target_value:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def linear_search(records, target_value, key):
    """
    Baseline scan: return the index of the first record whose
    record[key] == target_value, or -1 if absent.
    """
    for i, record in enumerate(records):
        if record[key] == target_value:
            return i
    return -1
