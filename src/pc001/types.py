"""Type definitions for PC-001 producer-consumer implementation."""

from dataclasses import dataclass
from typing import Protocol

ItemId = int


@dataclass
class Item:
    """Represents an item to be processed in the producer-consumer system.

    Attributes:
        item_id: Unique identifier for the item
        data: Optional data payload
    """

    item_id: ItemId
    data: str = ""

    def __str__(self) -> str:
        """String representation of the item."""
        return f"Item(id={self.item_id}, data='{self.data}')"


class QueueProtocol(Protocol):
    """Protocol defining the queue interface for producer-consumer operations."""

    def put(self, item: Item, block: bool = True, timeout: float | None = None) -> None:
        """Put an item into the queue.

        Args:
            item: The item to enqueue
            block: Whether to block if queue is full
            timeout: Optional timeout in seconds
        """
        ...

    def get(self, block: bool = True, timeout: float | None = None) -> Item:
        """Get an item from the queue.

        Args:
            block: Whether to block if queue is empty
            timeout: Optional timeout in seconds

        Returns:
            The dequeued item
        """
        ...

    def empty(self) -> bool:
        """Check if the queue is empty.

        Returns:
            True if queue is empty, False otherwise
        """
        ...

    def full(self) -> bool:
        """Check if the queue is full.

        Returns:
            True if queue is full, False otherwise
        """
        ...

    def qsize(self) -> int:
        """Get the current size of the queue.

        Returns:
            Number of items in the queue
        """
        ...
