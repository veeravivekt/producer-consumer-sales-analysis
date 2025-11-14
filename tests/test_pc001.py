"""Comprehensive tests for PC-001 producer-consumer implementation."""

import queue
import threading
import time

import pytest

from src.pc001.consumer import Consumer
from src.pc001.containers import DestinationContainer, SourceContainer
from src.pc001.producer import Producer
from src.pc001.queue_manager import ConditionQueue, StandardQueue, create_queue
from src.pc001.types import Item


class TestContainers:
    """Tests for SourceContainer and DestinationContainer."""

    def test_source_container_get_next(self) -> None:
        """Test SourceContainer.get_next() returns items in order."""
        items = [Item(item_id=i) for i in range(1, 6)]
        source = SourceContainer(items)

        retrieved = []
        while source.has_more():
            item = source.get_next()
            if item:
                retrieved.append(item)

        assert len(retrieved) == 5
        assert [item.item_id for item in retrieved] == [1, 2, 3, 4, 5]

    def test_source_container_has_more(self) -> None:
        """Test SourceContainer.has_more() correctly indicates availability."""
        items = [Item(item_id=i) for i in range(1, 4)]
        source = SourceContainer(items)

        assert source.has_more() is True
        source.get_next()
        assert source.has_more() is True
        source.get_next()
        assert source.has_more() is True
        source.get_next()
        assert source.has_more() is False

    def test_destination_container_thread_safe(self) -> None:
        """Test DestinationContainer is thread-safe."""
        destination = DestinationContainer()
        items = [Item(item_id=i) for i in range(1, 101)]

        def append_items(start: int, end: int) -> None:
            for i in range(start, end):
                destination.append(items[i])

        threads = []
        for i in range(0, 100, 25):
            thread = threading.Thread(target=append_items, args=(i, i + 25))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        assert destination.count() == 100
        collected = destination.get_items()
        assert len(collected) == 100


class TestConditionQueue:
    """Tests for ConditionQueue implementation."""

    def test_put_get_basic(self) -> None:
        """Test basic put and get operations."""
        q = ConditionQueue(capacity=5)
        item = Item(item_id=1, data="test")

        q.put(item)
        retrieved = q.get()

        assert retrieved.item_id == 1
        assert retrieved.data == "test"

    def test_capacity_limit(self) -> None:
        """Test queue respects capacity limit."""
        q = ConditionQueue(capacity=3)

        for i in range(3):
            q.put(Item(item_id=i))

        assert q.full() is True
        assert q.qsize() == 3

    def test_blocking_on_full(self) -> None:
        """Test put() blocks when queue is full."""
        q = ConditionQueue(capacity=2)
        q.put(Item(item_id=1))
        q.put(Item(item_id=2))

        # This should block, so we use a timeout
        start_time = time.time()
        result = []

        def put_item() -> None:
            try:
                q.put(Item(item_id=3), timeout=0.5)
                result.append("put")
            except queue.Full:
                result.append("full")

        thread = threading.Thread(target=put_item)
        thread.start()
        thread.join(timeout=1.0)

        elapsed = time.time() - start_time
        assert elapsed >= 0.4  # Should have blocked
        assert "full" in result or "put" in result

    def test_blocking_on_empty(self) -> None:
        """Test get() blocks when queue is empty."""
        q = ConditionQueue(capacity=5)
        result: list[Item] = []

        def get_item() -> None:
            try:
                item = q.get(timeout=0.5)
                result.append(item)
            except queue.Empty:
                result.append(None)

        thread = threading.Thread(target=get_item)
        thread.start()
        thread.join(timeout=1.0)

        assert len(result) == 1
        assert result[0] is None  # Should have timed out

    def test_notify_on_put(self) -> None:
        """Test that put() notifies waiting consumers."""
        q = ConditionQueue(capacity=5)
        result: list[Item] = []

        def consumer() -> None:
            item = q.get()
            result.append(item)

        thread = threading.Thread(target=consumer)
        thread.start()

        time.sleep(0.1)  # Give consumer time to block
        q.put(Item(item_id=1))
        thread.join(timeout=1.0)

        assert len(result) == 1
        assert result[0].item_id == 1

    def test_notify_on_get(self) -> None:
        """Test that get() notifies waiting producers."""
        q = ConditionQueue(capacity=2)
        q.put(Item(item_id=1))
        q.put(Item(item_id=2))

        result: list[str] = []

        def producer() -> None:
            try:
                q.put(Item(item_id=3), timeout=1.0)
                result.append("put")
            except queue.Full:
                result.append("full")

        thread = threading.Thread(target=producer)
        thread.start()

        time.sleep(0.1)  # Give producer time to block
        q.get()  # Make space
        thread.join(timeout=2.0)

        assert "put" in result


class TestStandardQueue:
    """Tests for StandardQueue wrapper."""

    def test_put_get_basic(self) -> None:
        """Test basic put and get operations."""
        q = StandardQueue(capacity=5)
        item = Item(item_id=1, data="test")

        q.put(item)
        retrieved = q.get()

        assert retrieved.item_id == 1
        assert retrieved.data == "test"

    def test_capacity_limit(self) -> None:
        """Test queue respects capacity limit."""
        q = StandardQueue(capacity=3)

        for i in range(3):
            q.put(Item(item_id=i))

        assert q.full() is True
        assert q.qsize() == 3


class TestQueueFactory:
    """Tests for create_queue factory function."""

    def test_create_condition_queue(self) -> None:
        """Test creating ConditionQueue."""
        q = create_queue("condition", capacity=10)
        assert isinstance(q, ConditionQueue)
        assert q.qsize() == 0

    def test_create_standard_queue(self) -> None:
        """Test creating StandardQueue."""
        q = create_queue("queue", capacity=10)
        assert isinstance(q, StandardQueue)
        assert q.qsize() == 0

    def test_create_invalid_implementation(self) -> None:
        """Test creating queue with invalid implementation raises error."""
        with pytest.raises(ValueError, match="Unknown implementation"):
            create_queue("invalid", capacity=10)


class TestProducerConsumer:
    """Integration tests for producer-consumer system."""

    def test_single_producer_single_consumer(self) -> None:
        """Test single producer and consumer process all items."""
        items = [Item(item_id=i) for i in range(1, 21)]
        source = SourceContainer(items)
        destination = DestinationContainer()
        q = ConditionQueue(capacity=5)

        producer = Producer(producer_id=1, source=source, queue=q, delay_ms=0, sentinel=None)
        consumer = Consumer(
            consumer_id=1,
            queue=q,
            destination=destination,
            delay_ms=0,
            sentinel=None,
            items_to_process=20,
        )

        producer.start()
        consumer.start()

        producer.join()
        consumer.join()

        collected = destination.get_items()
        assert len(collected) == 20
        assert {item.item_id for item in collected} == set(range(1, 21))

    def test_multiple_producers_multiple_consumers(self) -> None:
        """Test multiple producers and consumers process all items."""
        items = [Item(item_id=i) for i in range(1, 101)]
        source = SourceContainer(items)
        destination = DestinationContainer()
        q = ConditionQueue(capacity=10)

        producers = [
            Producer(producer_id=i, source=source, queue=q, delay_ms=0, sentinel=None)
            for i in range(1, 4)
        ]
        consumers = [
            Consumer(
                consumer_id=i,
                queue=q,
                destination=destination,
                delay_ms=0,
                sentinel=None,
                items_to_process=None,
            )
            for i in range(1, 4)
        ]

        # Start all threads
        for p in producers:
            p.start()
        for c in consumers:
            c.start()

        # Wait for producers to finish
        for p in producers:
            p.join()

        # Wait a bit for consumers to process remaining items
        time.sleep(0.5)

        # Stop consumers
        for c in consumers:
            c.stop()
        for c in consumers:
            c.join(timeout=2.0)

        collected = destination.get_items()
        # All items should be processed
        assert len(collected) == 100
        item_ids = [item.item_id for item in collected]
        assert len(set(item_ids)) == 100  # No duplicates

    def test_both_implementations_produce_same_results(self) -> None:
        """Test that both queue implementations produce identical results."""
        items = [Item(item_id=i) for i in range(1, 51)]

        for impl in ["condition", "queue"]:
            source = SourceContainer(items.copy())
            destination = DestinationContainer()
            q = create_queue(impl, capacity=5)

            producer = Producer(producer_id=1, source=source, queue=q, delay_ms=0, sentinel=None)
            consumer = Consumer(
                consumer_id=1,
                queue=q,
                destination=destination,
                delay_ms=0,
                sentinel=None,
                items_to_process=50,
            )

            producer.start()
            consumer.start()

            producer.join()
            consumer.join()

            collected = destination.get_items()
            assert len(collected) == 50
            item_ids = sorted([item.item_id for item in collected])
            assert item_ids == list(range(1, 51))

    def test_no_deadlock(self) -> None:
        """Test that the system doesn't deadlock."""
        items = [Item(item_id=i) for i in range(1, 1001)]
        source = SourceContainer(items)
        destination = DestinationContainer()
        q = ConditionQueue(capacity=20)

        producers = [
            Producer(producer_id=i, source=source, queue=q, delay_ms=1, sentinel=None)
            for i in range(1, 6)
        ]
        consumers = [
            Consumer(
                consumer_id=i,
                queue=q,
                destination=destination,
                delay_ms=2,
                sentinel=None,
                items_to_process=None,
            )
            for i in range(1, 6)
        ]

        # Start all threads
        for p in producers:
            p.start()
        for c in consumers:
            c.start()

        # Wait for producers with timeout
        for p in producers:
            p.join(timeout=10.0)
            assert not p.is_alive(), "Producer thread should have finished"

        # Wait for consumers with timeout
        time.sleep(1.0)  # Give consumers time to process remaining items
        for c in consumers:
            c.stop()
        for c in consumers:
            c.join(timeout=5.0)
            assert not c.is_alive(), "Consumer thread should have finished"

        # Verify all items were processed
        collected = destination.get_items()
        assert len(collected) == 1000

    def test_correct_item_counts(self) -> None:
        """Test that item counts are correct."""
        items = [Item(item_id=i) for i in range(1, 201)]
        source = SourceContainer(items)
        destination = DestinationContainer()
        q = ConditionQueue(capacity=15)

        producers = [
            Producer(producer_id=i, source=source, queue=q, delay_ms=0, sentinel=None)
            for i in range(1, 4)
        ]
        consumers = [
            Consumer(
                consumer_id=i,
                queue=q,
                destination=destination,
                delay_ms=0,
                sentinel=None,
                items_to_process=None,
            )
            for i in range(1, 4)
        ]

        for p in producers:
            p.start()
        for c in consumers:
            c.start()

        for p in producers:
            p.join()

        time.sleep(0.5)
        for c in consumers:
            c.stop()
        for c in consumers:
            c.join(timeout=2.0)

        # Check producer counts
        total_produced = sum(p.get_items_produced() for p in producers)
        assert total_produced == 200

        # Check consumer counts
        total_consumed = sum(c.get_items_consumed() for c in consumers)
        assert total_consumed == 200

        # Check destination
        assert destination.count() == 200
