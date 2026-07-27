def merge_sort(arr, key_func, reverse=False):
    """
    Guaranteed O(N log N) Stable Sort.
    
    DSA Concept: Merge Sort (Divide and Conquer).
    Splits the array into halves recursively, sorts them, and merges the sorted halves.
    Since it is a stable sort, it maintains the relative order of elements with equal keys,
    which is excellent for financial transaction records.
    
    Complexity:
        - Time: O(N log N) in all cases (best, average, worst).
        - Space: O(N) auxiliary space needed for merging sub-arrays.
        
    Parameters:
        - arr: List of elements to sort.
        - key_func: A lambda or function that extracts the comparison key from an element.
        - reverse: If True, sorts in descending order.
        
    Returns:
        A new sorted list (does not modify the input in-place, keeping function pure).
    """
    if len(arr) <= 1:
        return list(arr)

    # 1. Divide: Find midpoint and recursively split array
    mid = len(arr) // 2
    left_half = merge_sort(arr[:mid], key_func, reverse)
    right_half = merge_sort(arr[mid:], key_func, reverse)

    # 2. Conquer: Merge the sorted halves
    return _merge(left_half, right_half, key_func, reverse)

def _merge(left, right, key_func, reverse):
    """Helper function to merge two sorted lists."""
    merged = []
    i = 0  # pointer for left list
    j = 0  # pointer for right list

    while i < len(left) and j < len(right):
        left_val = key_func(left[i])
        right_val = key_func(right[j])

        # Define comparison based on sorting order
        if not reverse:
            # Ascending order
            if left_val <= right_val:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        else:
            # Descending order
            if left_val >= right_val:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1

    # Append any remaining elements
    merged.extend(left[i:])
    merged.extend(right[j:])
    
    return merged
