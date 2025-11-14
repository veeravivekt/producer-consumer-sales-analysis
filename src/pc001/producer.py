"""Producer thread implementation."""

import logging
import threading
import time

from src.pc001.containers import SourceContainer
from src.pc001.types import Item, QueueProtocol

logger = logging.getLogger(__name__)


class Producer(threading.Thread):
    """Producer thread that pulls items from SourceContainer and puts them in queue."""

    def __init__(
        self,
        producer_id: int,
        source: SourceContainer,
        queue: QueueProtocol,
        delay_ms: float,
        sentinel: Item | None = None,
    ) -> None:
        """Initialize a producer thread.

        Args:
            producer_id: Unique identifier for this producer
            source: SourceContainer to pull items from
            queue: Queue to put items into
            delay_ms: Delay in milliseconds between operations
            sentinel: Optional sentinel item to signal completion
        """
        super().__init__(name=f"Producer-{producer_id}", daemon=False)
        self.producer_id = producer_id
        self._source = source
        self._queue = queue
        self._delay_ms = delay_ms / 1000.0  # Convert to seconds
        self._sentinel = sentinel
        self._items_produced = 0
        self._lock = threading.Lock()

    def run(self) -> None:
        """Run the producer thread."""
        logger.info(
            "%s: Starting producer (delay=%.2fms)",
            self.name,
            self._delay_ms * 1000,
        )

        try:
            while self._source.has_more():
                item = self._source.get_next()
                if item is None:
                    break

                # Put item into queue (will block if full)
                self._queue.put(item, block=True)
                with self._lock:
                    self._items_produced += 1

                logger.info(
                    "%s: Produced %s (queue size: %d)",
                    self.name,
                    item,
                    self._queue.qsize(),
                )

                # Delay between operations
                if self._delay_ms > 0:
                    time.sleep(self._delay_ms)

            # Signal completion with sentinel if provided
            if self._sentinel is not None:
                self._queue.put(self._sentinel, block=True)
                logger.info("%s: Sent sentinel", self.name)

            logger.info(
                "%s: Finished (produced %d items)",
                self.name,
                self._items_produced,
            )
        except Exception as e:
            logger.error("%s: Error in producer: %s", self.name, e, exc_info=True)
            raise

    def get_items_produced(self) -> int:
        """Get the number of items produced by this thread.

        Returns:
            Number of items produced
        """
        with self._lock:
            return self._items_produced
