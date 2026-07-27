class Stack:
    """
    Custom Stack implementation for Undo Last Transaction functionality.
    
    DSA Concept: Last-In, First-Out (LIFO).
    This structure is ideal for tracking history where the most recent action 
    must be the first one reversed (e.g., undo operations).
    
    Complexity:
        - push: O(1) time complexity - appends item to end of list.
        - pop: O(1) time complexity - removes last item.
        - peek: O(1) time complexity - accesses last index.
        - is_empty: O(1) time complexity.
        - size: O(1) time complexity.
    """
    
    def __init__(self, initial_items=None):
        if initial_items is None:
            self._storage = []
        else:
            self._storage = list(initial_items)

    def push(self, item):
        """Add an element to the top of the stack."""
        self._storage.append(item)

    def pop(self):
        """Remove and return the top element of the stack. Raises IndexError if empty."""
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self._storage.pop()

    def peek(self):
        """Return the top element of the stack without removing it. Returns None if empty."""
        if self.is_empty():
            return None
        return self._storage[-1]

    def is_empty(self):
        """Check if the stack is empty."""
        return len(self._storage) == 0

    def size(self):
        """Return the number of elements in the stack."""
        return len(self._storage)

    def to_list(self):
        """Return the stack elements as a raw list."""
        return list(self._storage)

    def __repr__(self):
        return f"Stack({self._storage})"
