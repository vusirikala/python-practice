import asyncio
import threading
import time
import random
from collections import deque


# ─── Core primitive: Condition variable ───────────────────────────────────────
# A Condition wraps a Lock and adds a waiting list.
# wait_for(pred): atomically releases the lock, suspends the caller.
#   When notified, re-acquires the lock and re-checks pred.
#   If pred is still False, releases again and waits again. (no spurious wakeups)
# notify_all(): wakes every waiter so each can re-check its own predicate.
#
# BoundedQueue needs two predicates:
#   - put() waits while full   → wakes when a consumer removes an item
#   - get() waits while empty  → wakes when a producer adds an item
# One Condition + notify_all() covers both sides cleanly.


# ─── 1. Thread-safe BoundedQueue ─────────────────────────────────────────────

class QueueFull(Exception): pass
class QueueEmpty(Exception): pass

class BoundedQueue:
    def __init__(self, maxsize: int):
        self._maxsize = maxsize
        self._buf = deque()
        self._cond = threading.Condition()   # owns the underlying Lock

    # blocks until there is room
    def put(self, item, timeout=None):
        with self._cond:
            signalled = self._cond.wait_for(
                lambda: len(self._buf) < self._maxsize,
                timeout=timeout,
            )
            if not signalled:
                raise QueueFull("timed out waiting for space")
            self._buf.append(item)
            self._cond.notify_all()          # wake any blocked get() callers

    # blocks until there is an item
    def get(self, timeout=None):
        with self._cond:
            signalled = self._cond.wait_for(
                lambda: len(self._buf) > 0,
                timeout=timeout,
            )
            if not signalled:
                raise QueueEmpty("timed out waiting for item")
            item = self._buf.popleft()
            self._cond.notify_all()          # wake any blocked put() callers
            return item

    def put_nowait(self, item):
        with self._cond:
            if len(self._buf) >= self._maxsize:
                raise QueueFull("queue is full")
            self._buf.append(item)
            self._cond.notify_all()

    def get_nowait(self):
        with self._cond:
            if not self._buf:
                raise QueueEmpty("queue is empty")
            item = self._buf.popleft()
            self._cond.notify_all()
            return item

    def qsize(self):
        with self._cond:
            return len(self._buf)

    def empty(self):
        with self._cond:
            return not self._buf

    def full(self):
        with self._cond:
            return len(self._buf) >= self._maxsize


STOP = object()

def thread_producer(q: BoundedQueue, name: str, items: int):
    for i in range(items):
        item = f"{name}-item-{i}"
        q.put(item)
        print(f"  [producer {name}] put {item!r}  (qsize={q.qsize()})")
        time.sleep(random.uniform(0.05, 0.1))
    print(f"  [producer {name}] done")

def thread_consumer(q: BoundedQueue, name: str):
    while True:
        item = q.get()
        if item is STOP:
            break
        print(f"  [consumer {name}] got {item!r}")
        time.sleep(random.uniform(0.1, 0.2))

def demo_thread_bounded_queue():
    print("\n=== BoundedQueue (threads, maxsize=3) ===")
    q = BoundedQueue(maxsize=3)
    num_consumers = 3

    producers = [
        threading.Thread(target=thread_producer, args=(q, f"P{i}", 4))
        for i in range(2)
    ]
    consumers = [
        threading.Thread(target=thread_consumer, args=(q, f"C{i}"))
        for i in range(num_consumers)
    ]

    for t in consumers + producers:
        t.start()

    for t in producers:
        t.join()

    for _ in range(num_consumers):
        q.put(STOP)              # one sentinel per consumer

    for t in consumers:
        t.join()


# ─── 2. Async AsyncBoundedQueue ──────────────────────────────────────────────

class AsyncBoundedQueue:
    def __init__(self, maxsize: int):
        self._maxsize = maxsize
        self._buf = deque()
        self._cond = asyncio.Condition()     # asyncio-native Condition

    async def put(self, item):
        async with self._cond:
            # wait_for suspends this coroutine (releases the Condition's lock)
            # until the predicate is True, then re-acquires before returning
            await self._cond.wait_for(lambda: len(self._buf) < self._maxsize)
            self._buf.append(item)
            self._cond.notify_all()

    async def get(self):
        async with self._cond:
            await self._cond.wait_for(lambda: len(self._buf) > 0)
            item = self._buf.popleft()
            self._cond.notify_all()
            return item

    def put_nowait(self, item):
        if len(self._buf) >= self._maxsize:
            raise QueueFull("queue is full")
        self._buf.append(item)

    def get_nowait(self):
        if not self._buf:
            raise QueueEmpty("queue is empty")
        return self._buf.popleft()

    def qsize(self):
        return len(self._buf)

    def empty(self):
        return not self._buf

    def full(self):
        return len(self._buf) >= self._maxsize


async def async_producer(q: AsyncBoundedQueue, name: str, items: int):
    for i in range(items):
        item = f"{name}-item-{i}"
        await q.put(item)
        print(f"  [producer {name}] put {item!r}  (qsize={q.qsize()})")
        await asyncio.sleep(random.uniform(0.05, 0.15))
    print(f"  [producer {name}] done")

async def async_consumer(q: AsyncBoundedQueue, name: str):
    while True:
        item = await q.get()
        print(f"  [consumer {name}] got {item!r}")
        await asyncio.sleep(random.uniform(0.1, 0.3))

async def demo_async_bounded_queue():
    print("\n=== AsyncBoundedQueue (asyncio, maxsize=3) ===")
    q = AsyncBoundedQueue(maxsize=3)

    producers = [
        asyncio.create_task(async_producer(q, f"P{i}", 5))
        for i in range(2)
    ]
    consumers = [
        asyncio.create_task(async_consumer(q, f"C{i}"))
        for i in range(3)
    ]

    await asyncio.gather(*producers)

    # drain remaining items then cancel the infinite consumer loops
    while not q.empty():
        await asyncio.sleep(0.05)

    for c in consumers:
        c.cancel()
    await asyncio.gather(*consumers, return_exceptions=True)


# ─── 3. Demonstrating actual back-pressure ────────────────────────────────────
# Fast producer, slow consumer — shows producer blocking at the queue boundary.

async def demo_backpressure():
    print("\n=== back-pressure: fast producer blocked by slow consumer ===")
    q = AsyncBoundedQueue(maxsize=2)

    async def fast_producer():
        for i in range(6):
            print(f"  producer: trying to put item-{i} ...")
            await q.put(f"item-{i}")
            print(f"  producer: put item-{i}  (qsize={q.qsize()})")

    async def slow_consumer():
        for _ in range(6):
            await asyncio.sleep(0.4)   # simulate slow processing
            item = await q.get()
            print(f"  consumer: got {item!r}  (qsize={q.qsize()})")

    await asyncio.gather(fast_producer(), slow_consumer())


# ─── main ─────────────────────────────────────────────────────────────────────

async def async_main():
    await demo_async_bounded_queue()
    await demo_backpressure()

if __name__ == "__main__":
    demo_thread_bounded_queue()
    asyncio.run(async_main())
