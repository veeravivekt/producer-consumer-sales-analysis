"""Consumer thread implementation."""

import logging
import queue
import threading
import time

from src.pc001.containers import DestinationContainer
from src.pc001.types import Item, QueueProtocol

logger = logging.getLogger(__name__)


class Consumer(threading.Thread):
    """Consumer thread that gets items from queue and appends to DestinationContainer."""

    def __init__(
        self,
        consumer_id: int,
        queue: QueueProtocol,
        destination: DestinationContainer,
        delay_ms: float,
        sentinel: Item | None = None,
        items_to_process: int | None = None,
    ) -> None:
        """Initialize a consumer thread.

        Args:
            consumer_id: Unique identifier for this consumer
            queue: Queue to get items from
            destination: DestinationContainer to append items to
            delay_ms: Delay in milliseconds between operations
            sentinel: Optional sentinel item to signal completion
            items_to_process: Optional limit on number of items to process
        """
        super().__init__(name=f"Consumer-{consumer_id}", daemon=False)
        self.consumer_id = consumer_id
        self._queue = queue
        self._destination = destination
        self._delay_ms = delay_ms / 1000.0  # Convert to seconds
        self._sentinel = sentinel
        self._items_to_process = items_to_process
        self._items_consumed = 0
        self._lock = threading.Lock()
        self._should_stop = False

    def run(self) -> None:
        """Run the consumer thread."""
        logger.info(
            "%s: Starting consumer (delay=%.2fms)",
            self.name,
            self._delay_ms * 1000,
        )

        try:
            while not self._should_stop:
                # Check if we've processed enough items
                if self._items_to_process is not None:
                    with self._lock:
                        if self._items_consumed >= self._items_to_process:
                            break

                # Get item from queue (use timeout to allow checking _should_stop)
                try:
                    item = self._queue.get(block=True, timeout=0.1)
                except queue.Empty:
                    # Timeout allows us to check _should_stop flag
                    continue

                # Check for sentinel
                if self._sentinel is not None and item == self._sentinel:
                    logger.info("%s: Received sentinel, stopping", self.name)
                    # Put sentinel back for other consumers
                    self._queue.put(self._sentinel, block=True)
                    break

                # Process item
                self._destination.append(item)
                with self._lock:
                    self._items_consumed += 1

                logger.info(
                    "%s: Consumed %s (queue size: %d, total consumed: %d)",
                    self.name,
                    item,
                    self._queue.qsize(),
                    self._items_consumed,
                )

                # Delay between operations
                if self._delay_ms > 0:
                    time.sleep(self._delay_ms)

            logger.info(
                "%s: Finished (consumed %d items)",
                self.name,
                self._items_consumed,
            )
        except Exception as e:
            logger.error("%s: Error in consumer: %s", self.name, e, exc_info=True)
            raise

    def stop(self) -> None:
        """Signal the consumer to stop."""
        self._should_stop = True

    def get_items_consumed(self) -> int:
        """Get the number of items consumed by this thread.

        Returns:
            Number of items consumed
        """
        with self._lock:
            return self._items_consumed
