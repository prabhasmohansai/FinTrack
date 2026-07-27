class Queue:
    """
    Custom Queue implementation for Notification system.
    
    DSA Concept: First-In, First-Out (FIFO).
    Notifications can be processed in the order they occur.
    
    Optimized Implementation:
        Instead of using list.pop(0) which is O(N) due to shifting all elements,
        this implementation maintains a 'head' pointer index to achieve true O(1) dequeue.
        
    Complexity:
        - enqueue: O(1) time complexity - appends to end of list.
        - dequeue: O(1) time complexity - increments head pointer.
        - peek_front: O(1) time complexity - accesses current head index.
        - is_empty: O(1) time complexity.
        - size: O(1) time complexity.
    """
    
    def __init__(self, initial_items=None):
        self._storage = []
        self._head = 0  # Pointer to the front of the queue
        
        if initial_items is not None:
            for item in initial_items:
                self.enqueue(item)

    def enqueue(self, item):
        """Add an element to the back of the queue."""
        self._storage.append(item)

    def dequeue(self):
        """Remove and return the front element of the queue. Raises IndexError if empty."""
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        
        item = self._storage[self._head]
        self._storage[self._head] = None  # Free reference for garbage collection
        self._head += 1
        
        # Periodically clean up storage list to free memory when buffer grows too large
        if self._head > 100 and self._head > len(self._storage) // 2:
            self._storage = self._storage[self._head:]
            self._head = 0
            
        return item

    def peek_front(self):
        """Return the front element of the queue without removing it. Returns None if empty."""
        if self.is_empty():
            return None
        return self._storage[self._head]

    def is_empty(self):
        """Check if the queue is empty."""
        return self.size() == 0

    def size(self):
        """Return the number of elements in the queue."""
        return len(self._storage) - self._head

    def to_list(self):
        """Return the queue elements as a list from front to back."""
        return [item for item in self._storage[self._head:] if item is not None]

    def __repr__(self):
        active_items = self.to_list()
        return f"Queue({active_items})"
