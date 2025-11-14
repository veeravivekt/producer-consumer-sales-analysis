"""CLI entrypoint for PC-001 producer-consumer demonstration."""

import argparse
import logging
import sys
import time
from typing import Literal, cast

from src.pc001.consumer import Consumer
from src.pc001.containers import DestinationContainer, SourceContainer
from src.pc001.producer import Producer
from src.pc001.queue_manager import create_queue
from src.pc001.types import Item

logger = logging.getLogger(__name__)


def setup_logging() -> None:
    """Configure logging with INFO level."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def create_items(count: int) -> list[Item]:
    """Create a list of items for processing.

    Args:
        count: Number of items to create

    Returns:
        List of Item instances
    """
    return [Item(item_id=i, data=f"data-{i}") for i in range(1, count + 1)]


def run_demo(
    items: int,
    queue_capacity: int,
    num_producers: int,
    num_consumers: int,
    prod_delay_ms: float,
    cons_delay_ms: float,
    implementation: Literal["condition", "queue"],
) -> None:
    """Run the producer-consumer demonstration.

    Args:
        items: Total number of items to process
        queue_capacity: Maximum capacity of the queue
        num_producers: Number of producer threads
        num_consumers: Number of consumer threads
        prod_delay_ms: Delay between producer operations in milliseconds
        cons_delay_ms: Delay between consumer operations in milliseconds
        implementation: Queue implementation ("condition" or "queue")
    """
    logger.info("=" * 60)
    logger.info("PC-001: Producer-Consumer Demonstration")
    logger.info("=" * 60)
    logger.info("Configuration:")
    logger.info("  Items: %d", items)
    logger.info("  Queue Capacity: %d", queue_capacity)
    logger.info("  Producers: %d", num_producers)
    logger.info("  Consumers: %d", num_consumers)
    logger.info("  Producer Delay: %.2f ms", prod_delay_ms)
    logger.info("  Consumer Delay: %.2f ms", cons_delay_ms)
    logger.info("  Implementation: %s", implementation)
    logger.info("=" * 60)

    # Create items
    item_list = create_items(items)
    source = SourceContainer(item_list)

    # Create queue
    queue = create_queue(implementation, queue_capacity)

    # Create destination container
    destination = DestinationContainer()

    # Create sentinel item
    sentinel = Item(item_id=-1, data="SENTINEL")

    # Create and start producers
    producers: list[Producer] = []
    for i in range(num_producers):
        producer = Producer(
            producer_id=i + 1,
            source=source,
            queue=queue,
            delay_ms=prod_delay_ms,
            sentinel=None,  # We'll send sentinels after all producers finish
        )
        producers.append(producer)

    # Create and start consumers
    consumers: list[Consumer] = []
    for i in range(num_consumers):
        consumer = Consumer(
            consumer_id=i + 1,
            queue=queue,
            destination=destination,
            delay_ms=cons_delay_ms,
            sentinel=sentinel,
            items_to_process=None,  # Process until sentinel
        )
        consumers.append(consumer)

    # Start all threads
    start_time = time.time()
    logger.info("Starting all threads...")

    for producer in producers:
        producer.start()

    for consumer in consumers:
        consumer.start()

    # Wait for all producers to finish
    logger.info("Waiting for producers to finish...")
    for producer in producers:
        producer.join()
        logger.info(
            "Producer %d finished (produced %d items)",
            producer.producer_id,
            producer.get_items_produced(),
        )

    # Send sentinels (one per consumer) to signal completion
    logger.info("Sending sentinels to consumers...")
    for _ in range(num_consumers):
        queue.put(sentinel, block=True)

    # Wait for all consumers to finish
    logger.info("Waiting for consumers to finish...")
    for consumer in consumers:
        consumer.join()
        logger.info(
            "Consumer %d finished (consumed %d items)",
            consumer.consumer_id,
            consumer.get_items_consumed(),
        )

    elapsed_time = time.time() - start_time

    # Verify results
    collected_items = destination.get_items()
    collected_count = len(collected_items)

    # Filter out sentinel items
    actual_items = [item for item in collected_items if item.item_id != -1]
    actual_count = len(actual_items)

    logger.info("=" * 60)
    logger.info("Results:")
    logger.info("  Expected items: %d", items)
    logger.info("  Collected items: %d", actual_count)
    logger.info("  Total collected (including sentinels): %d", collected_count)
    logger.info("  Elapsed time: %.2f seconds", elapsed_time)
    logger.info("  Items/second: %.2f", actual_count / elapsed_time if elapsed_time > 0 else 0)

    # Verify all items were processed
    if actual_count == items:
        logger.info("✓ SUCCESS: All items were processed correctly")
    else:
        logger.error("✗ FAILURE: Item count mismatch!")
        logger.error("  Missing items: %d", items - actual_count)
        sys.exit(1)

    # Verify no duplicates
    item_ids = [item.item_id for item in actual_items]
    if len(item_ids) != len(set(item_ids)):
        logger.error("✗ FAILURE: Duplicate items detected!")
        sys.exit(1)
    else:
        logger.info("✓ SUCCESS: No duplicate items")

    logger.info("=" * 60)


def cli() -> None:
    """Command-line interface entry point."""
    parser = argparse.ArgumentParser(
        description="PC-001: Producer-Consumer with thread synchronization"
    )
    parser.add_argument(
        "--items",
        type=int,
        default=100,
        help="Total number of items to process (default: 100)",
    )
    parser.add_argument(
        "--queue-capacity",
        type=int,
        default=10,
        help="Maximum capacity of the queue (default: 10)",
    )
    parser.add_argument(
        "--producers",
        type=int,
        default=2,
        help="Number of producer threads (default: 2)",
    )
    parser.add_argument(
        "--consumers",
        type=int,
        default=2,
        help="Number of consumer threads (default: 2)",
    )
    parser.add_argument(
        "--prod-delay-ms",
        type=float,
        default=5.0,
        help="Delay between producer operations in milliseconds (default: 5.0)",
    )
    parser.add_argument(
        "--cons-delay-ms",
        type=float,
        default=10.0,
        help="Delay between consumer operations in milliseconds (default: 10.0)",
    )
    parser.add_argument(
        "--impl",
        type=str,
        choices=["condition", "queue", "standard"],
        default="condition",
        help="Queue implementation: 'condition', 'queue', or 'standard' (default: condition)",
    )

    args = parser.parse_args()

    # Normalize 'standard' to 'queue' for backward compatibility
    implementation: Literal["condition", "queue"] = cast(
        Literal["condition", "queue"], "queue" if args.impl == "standard" else args.impl
    )

    # Validate arguments
    if args.items <= 0:
        parser.error("--items must be positive")
    if args.queue_capacity <= 0:
        parser.error("--queue-capacity must be positive")
    if args.producers <= 0:
        parser.error("--producers must be positive")
    if args.consumers <= 0:
        parser.error("--consumers must be positive")
    if args.prod_delay_ms < 0:
        parser.error("--prod-delay-ms must be non-negative")
    if args.cons_delay_ms < 0:
        parser.error("--cons-delay-ms must be non-negative")

    setup_logging()

    try:
        run_demo(
            items=args.items,
            queue_capacity=args.queue_capacity,
            num_producers=args.producers,
            num_consumers=args.consumers,
            prod_delay_ms=args.prod_delay_ms,
            cons_delay_ms=args.cons_delay_ms,
            implementation=implementation,
        )
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error("Error: %s", e, exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()
