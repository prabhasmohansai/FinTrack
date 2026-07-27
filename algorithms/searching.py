def binary_search_by_amount(sorted_arr, target_amount, tolerance=0.001):
    """
    Search for a transaction in a pre-sorted array by its amount using Binary Search.
    
    DSA Concept: Binary Search (Divide and Conquer).
    Halves the search space at each step, checking the middle element.
    Requires the array to be sorted by the search key (amount).
    
    Complexity:
        - Time: O(log N) - extremely fast for large datasets.
        - Space: O(1) - auxiliary space (performed iteratively).
        
    Parameters:
        - sorted_arr: List of transaction dicts sorted in ascending order of amount.
        - target_amount: float/decimal amount to search for.
        - tolerance: float tolerance for comparing float numbers.
        
    Returns:
        Index of the matching transaction if found, else -1.
    """
    low = 0
    high = len(sorted_arr) - 1

    while low <= high:
        mid = (low + high) // 2
        mid_amount = float(sorted_arr[mid]['amount'])

        if abs(mid_amount - float(target_amount)) <= tolerance:
            return mid  # Found target index
        elif mid_amount < float(target_amount):
            low = mid + 1
        else:
            high = mid - 1

    return -1  # Target not found

def linear_search_by_keyword(arr, keyword):
    """
    Search for transactions that match a keyword in their source, category, or description.
    
    DSA Concept: Linear Search.
    Scans every element sequentially. Necessary for unsorted lists or multi-field 
    keyword matching where binary search cannot be applied.
    
    Complexity:
        - Time: O(N) - worst-case search space is the size of the list.
        - Space: O(1) - constant memory.
        
    Parameters:
        - arr: List of transaction dictionaries.
        - keyword: string target.
        
    Returns:
        A list of matching transaction dictionaries.
    """
    if not keyword:
        return list(arr)
        
    matches = []
    kw_lower = keyword.lower()
    
    for item in arr:
        src_cat = str(item.get('source_or_category', '')).lower()
        desc = str(item.get('description', '')).lower()
        
        if kw_lower in src_cat or kw_lower in desc:
            matches.append(item)
            
    return matches
