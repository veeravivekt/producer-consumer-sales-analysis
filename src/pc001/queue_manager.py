"""Queue manager with Condition-based and queue.Queue implementations."""

import queue
import threading
import time
from collections import deque
from typing import Literal

from src.pc001.types import Item, QueueProtocol


class ConditionQueue(QueueProtocol):
    """Bounded queue implementation using threading.Condition and deque.

    This implementation demonstrates classic producer-consumer synchronization
    using Condition variables with wait/notify semantics.
    """

    def __init__(self, capacity: int) -> None:
        """Initialize a bounded queue with specified capacity.

        Args:
            capacity: Maximum number of items the queue can hold
        """
        if capacity <= 0:
            raise ValueError("Capacity must be positive")
        self._capacity = capacity
        self._buffer: deque[Item] = deque(maxlen=capacity)
        self._condition = threading.Condition()

    def put(self, item: Item, block: bool = True, timeout: float | None = None) -> None:
        """Put an item into the queue, blocking if full.

        Args:
            item: The item to enqueue
            block: Whether to block if queue is full
            timeout: Optional timeout in seconds

        Raises:
            queue.Full: If queue is full and block=False or timeout expires
        """
        with self._condition:
            if not block:
                if len(self._buffer) >= self._capacity:
                    raise queue.Full
                self._buffer.append(item)
                self._condition.notify_all()
                return

            # Block until space is available
            if timeout is None:
                while len(self._buffer) >= self._capacity:
                    self._condition.wait()
            else:
                end_time = time.time() + timeout
                while len(self._buffer) >= self._capacity:
                    remaining = end_time - time.time()
                    if remaining <= 0:
                        raise queue.Full
                    self._condition.wait(timeout=remaining)

            self._buffer.append(item)
            self._condition.notify_all()

    def get(self, block: bool = True, timeout: float | None = None) -> Item:
        """Get an item from the queue, blocking if empty.

        Args:
            block: Whether to block if queue is empty
            timeout: Optional timeout in seconds

        Returns:
            The dequeued item

        Raises:
            queue.Empty: If queue is empty and block=False or timeout expires
        """
        with self._condition:
            if not block:
                if len(self._buffer) == 0:
                    raise queue.Empty
                item = self._buffer.popleft()
                self._condition.notify_all()
                return item

            # Block until item is available
            if timeout is None:
                while len(self._buffer) == 0:
                    self._condition.wait()
            else:
                end_time = time.time() + timeout
                while len(self._buffer) == 0:
                    remaining = end_time - time.time()
                    if remaining <= 0:
                        raise queue.Empty
                    self._condition.wait(timeout=remaining)

            item = self._buffer.popleft()
            self._condition.notify_all()
            return item

    def empty(self) -> bool:
        """Check if the queue is empty.

        Returns:
            True if queue is empty, False otherwise
        """
        with self._condition:
            return len(self._buffer) == 0

    def full(self) -> bool:
        """Check if the queue is full.

        Returns:
            True if queue is full, False otherwise
        """
        with self._condition:
            return len(self._buffer) >= self._capacity

    def qsize(self) -> int:
        """Get the current size of the queue.

        Returns:
            Number of items in the queue
        """
        with self._condition:
            return len(self._buffer)


class StandardQueue(QueueProtocol):
    """Wrapper around queue.Queue for comparison with ConditionQueue."""

    def __init__(self, capacity: int) -> None:
        """Initialize a standard queue with specified capacity.

        Args:
            capacity: Maximum number of items the queue can hold
        """
        if capacity <= 0:
            raise ValueError("Capacity must be positive")
        self._queue: queue.Queue[Item] = queue.Queue(maxsize=capacity)

    def put(self, item: Item, block: bool = True, timeout: float | None = None) -> None:
        """Put an item into the queue.

        Args:
            item: The item to enqueue
            block: Whether to block if queue is full
            timeout: Optional timeout in seconds

        Raises:
            queue.Full: If queue is full and block=False or timeout expires
        """
        self._queue.put(item, block=block, timeout=timeout)

    def get(self, block: bool = True, timeout: float | None = None) -> Item:
        """Get an item from the queue.

        Args:
            block: Whether to block if queue is empty
            timeout: Optional timeout in seconds

        Returns:
            The dequeued item

        Raises:
            queue.Empty: If queue is empty and block=False or timeout expires
        """
        return self._queue.get(block=block, timeout=timeout)

    def empty(self) -> bool:
        """Check if the queue is empty.

        Returns:
            True if queue is empty, False otherwise
        """
        return self._queue.empty()

    def full(self) -> bool:
        """Check if the queue is full.

        Returns:
            True if queue is full, False otherwise
        """
        return self._queue.full()

    def qsize(self) -> int:
        """Get the current size of the queue.

        Returns:
            Number of items in the queue
        """
        return self._queue.qsize()


def create_queue(implementation: Literal["condition", "queue"], capacity: int) -> QueueProtocol:
    """Create a queue instance based on the specified implementation.

    Args:
        implementation: Either "condition" for ConditionQueue or "queue" for StandardQueue
        capacity: Maximum capacity of the queue

    Returns:
        Queue instance implementing QueueProtocol

    Raises:
        ValueError: If implementation is not "condition" or "queue"
    """
    if implementation == "condition":
        return ConditionQueue(capacity)
    elif implementation == "queue":
        return StandardQueue(capacity)
    else:
        raise ValueError(f"Unknown implementation: {implementation}")
