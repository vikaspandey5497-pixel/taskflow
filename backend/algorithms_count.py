"""
Comparison-counting wrappers around the same logic as algorithms.py.
These do not call the plain functions internally (to keep an honest,
independent comparison count) but implement identical behavior.
"""


def insertion_sort_count(records, key):
    """
    Sort records in place exactly as insertion_sort does, returning only
    the integer count of key-value comparisons performed.
    """
    comparisons = 0
    for i in range(1, len(records)):
        current = records[i]
        current_val = current[key]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if records[j][key] > current_val:
                records[j + 1] = records[j]
                j -= 1
            else:
                break
        records[j + 1] = current
    return comparisons


def binary_search_count(sorted_records, target_value, key):
    """
    Return {"index": ..., "comparison_count": ...} for a binary search
    over sorted_records.
    """
    comparisons = 0
    low, high = 0, len(sorted_records) - 1
    index = -1
    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        mid_val = sorted_records[mid][key]
        if mid_val == target_value:
            index = mid
            break
        elif mid_val < target_value:
            low = mid + 1
        else:
            high = mid - 1
    return {"index": index, "comparison_count": comparisons}


def linear_search_count(records, target_value, key):
    """
    Return {"index": ..., "comparison_count": ...} for a linear search
    over records. When the target is absent, comparison_count equals
    len(records) because every element must be checked.
    """
    comparisons = 0
    index = -1
    for i, record in enumerate(records):
        comparisons += 1
        if record[key] == target_value:
            index = i
            break
    return {"index": index, "comparison_count": comparisons}
