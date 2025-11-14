"""Container classes for source and destination items."""

import threading

from src.pc001.types import Item


class SourceContainer:
    """Container holding preloaded items for producers to consume.

    This is a simple read-only container that producers pull from.
    """

    def __init__(self, items: list[Item]) -> None:
        """Initialize source container with items.

        Args:
            items: List of items to be processed
        """
        self._items = items
        self._index = 0
        self._lock = threading.Lock()

    def get_next(self) -> Item | None:
        """Get the next item from the container.

        Returns:
            Next item if available, None if all items have been consumed
        """
        with self._lock:
            if self._index >= len(self._items):
                return None
            item = self._items[self._index]
            self._index += 1
            return item

    def has_more(self) -> bool:
        """Check if there are more items available.

        Returns:
            True if more items are available, False otherwise
        """
        with self._lock:
            return self._index < len(self._items)

    def remaining_count(self) -> int:
        """Get the number of remaining items.

        Returns:
            Number of items not yet consumed
        """
        with self._lock:
            return max(0, len(self._items) - self._index)


class DestinationContainer:
    """Thread-safe container for collecting processed items from consumers."""

    def __init__(self) -> None:
        """Initialize an empty destination container."""
        self._items: list[Item] = []
        self._lock = threading.Lock()

    def append(self, item: Item) -> None:
        """Append an item to the container.

        Args:
            item: The item to append
        """
        with self._lock:
            self._items.append(item)

    def get_items(self) -> list[Item]:
        """Get all collected items.

        Returns:
            Copy of the list of collected items
        """
        with self._lock:
            return self._items.copy()

    def count(self) -> int:
        """Get the number of items in the container.

        Returns:
            Number of items collected
        """
        with self._lock:
            return len(self._items)

    def clear(self) -> None:
        """Clear all items from the container."""
        with self._lock:
            self._items.clear()
