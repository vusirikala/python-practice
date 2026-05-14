import asyncio
import threading
import queue
import time
import random

# ─── 1. asyncio.Queue with maxsize ───────────────────────────────────────────
# When maxsize > 0 the queue blocks puts once full — natural back-pressure.
# Producers must await put(); consumers must await get().

async def async_producer(q: asyncio.Queue, name: str, items: int):
    for i in range(items):
        item = f"{name}-item-{i}"
        await q.put(item)          # blocks here if queue is full
        print(f"[producer {name}] put {item!r}  (qsize={q.qsize()})")
        await asyncio.sleep(random.uniform(0.05, 0.15))
    print(f"[producer {name}] done")

async def async_consumer(q: asyncio.Queue, name: str):
    while True:
        item = await q.get()       # blocks until an item is available
        print(f"[consumer {name}] got {item!r}")
        await asyncio.sleep(random.uniform(0.1, 0.3))   # simulate work
        q.task_done()              # signals that the item has been processed

async def demo_asyncio_bounded_queue():
    print("\n=== asyncio bounded queue (maxsize=3) ===")
    q = asyncio.Queue(maxsize=3)

    # Two producers, three consumers
    producers = [
        asyncio.create_task(async_producer(q, "P1", 5)),
        asyncio.create_task(async_producer(q, "P2", 5)),
    ]
    consumers = [
        asyncio.create_task(async_consumer(q, f"C{i}")) for i in range(3)
    ]

    await asyncio.gather(*producers)   # wait for all producers to finish
    await q.join()                     # wait until all items are task_done()

    for c in consumers:
        c.cancel()                     # consumers loop forever; cancel them
    await asyncio.gather(*consumers, return_exceptions=True)


# ─── 2. put_nowait / get_nowait ───────────────────────────────────────────────
# Use these when you want to fail fast instead of blocking.
# QueueFull / QueueEmpty are raised immediately.

async def demo_nowait():
    print("\n=== put_nowait / get_nowait ===")
    q = asyncio.Queue(maxsize=2)
    q.put_nowait("a")
    q.put_nowait("b")

    try:
        q.put_nowait("c")          # queue is full → raises QueueFull
    except asyncio.QueueFull:
        print("QueueFull caught — queue is at capacity")

    print(f"got: {q.get_nowait()}")
    print(f"got: {q.get_nowait()}")

    try:
        q.get_nowait()             # queue is empty → raises QueueEmpty
    except asyncio.QueueEmpty:
        print("QueueEmpty caught — nothing left to consume")


# ─── 3. threading.BoundedSemaphore as a manual bounded queue ──────────────────
# queue.Queue(maxsize) is the thread-safe bounded queue.
# Internally it uses Condition variables for blocking put/get.

STOP = object()   # sentinel to signal consumers to exit

def thread_producer(q: queue.Queue, name: str, items: int):
    for i in range(items):
        item = f"{name}-item-{i}"
        q.put(item)                # blocks if queue is full (default timeout=None)
        print(f"[thread producer {name}] put {item!r}  (qsize={q.qsize()})")
        time.sleep(random.uniform(0.05, 0.1))
    print(f"[thread producer {name}] done")

def thread_consumer(q: queue.Queue, name: str):
    while True:
        item = q.get()
        if item is STOP:
            q.task_done()
            break
        print(f"[thread consumer {name}] got {item!r}")
        time.sleep(random.uniform(0.1, 0.2))
        q.task_done()

def demo_threading_bounded_queue():
    print("\n=== threading bounded queue (maxsize=3) ===")
    q = queue.Queue(maxsize=3)

    producers = [
        threading.Thread(target=thread_producer, args=(q, f"P{i}", 4), daemon=True)
        for i in range(2)
    ]
    num_consumers = 3
    consumers = [
        threading.Thread(target=thread_consumer, args=(q, f"C{i}"), daemon=True)
        for i in range(num_consumers)
    ]

    for t in consumers + producers:
        t.start()

    for t in producers:
        t.join()                   # wait for producers to finish

    # Send one STOP sentinel per consumer thread
    for _ in range(num_consumers):
        q.put(STOP)

    q.join()                       # wait until all task_done() calls match gets
    for t in consumers:
        t.join()


# ─── 4. Priority queue (bounded) ─────────────────────────────────────────────
# asyncio.PriorityQueue orders items by (priority, value).
# Lower number = higher priority.

async def demo_priority_queue():
    print("\n=== asyncio PriorityQueue (bounded, maxsize=5) ===")
    q = asyncio.PriorityQueue(maxsize=5)

    tasks = [(3, "low-prio"), (1, "high-prio"), (2, "mid-prio"), (1, "also-high")]
    for item in tasks:
        await q.put(item)

    while not q.empty():
        priority, value = await q.get()
        print(f"  priority={priority}  value={value!r}")
        q.task_done()


# ─── main ─────────────────────────────────────────────────────────────────────

async def async_main():
    await demo_asyncio_bounded_queue()
    await demo_nowait()
    await demo_priority_queue()

if __name__ == "__main__":
    asyncio.run(async_main())
    demo_threading_bounded_queue()
