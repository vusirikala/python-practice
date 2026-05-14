
# Combining asyncio with threading
#
# Common patterns:
#
#   A. Event loop in a background thread
#      → main thread is synchronous; async work runs in a dedicated thread.
#      → Use asyncio.run_coroutine_threadsafe() to submit coroutines from
#        the main (or any other) thread into that background loop.
#
#   B. Blocking calls inside an async program  (run_in_executor)
#      → async event loop is primary; blocking/CPU work is pushed to threads.
#      → Covered in event_loop.py; shown briefly here for contrast.
#
#   C. asyncio.to_thread  (Python 3.9+)
#      → Sugar over run_in_executor; runs a sync function in a thread pool
#        and returns an awaitable.
#
# Rule of thumb:
#   Synchronous main + async workers  →  pattern A (loop in a thread)
#   Async main + blocking workers     →  pattern B/C (executor / to_thread)

import asyncio
import threading
import time
import concurrent.futures


# ── A. Event loop running in a background thread ─────────────────────────────

class BackgroundLoop:
    """
    Wraps an asyncio event loop that runs on a dedicated daemon thread.
    Any thread can submit coroutines via submit().
    """

    def __init__(self):
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(
            target=self._loop.run_forever,
            daemon=True,        # dies when the main program exits
            name="asyncio-bg-loop",
        )
        self._thread.start()

    def submit(self, coro) -> concurrent.futures.Future:
        """
        Thread-safe. Returns a concurrent.futures.Future that resolves
        when the coroutine completes.
        """
        return asyncio.run_coroutine_threadsafe(coro, self._loop)

    def shutdown(self):
        self._loop.call_soon_threadsafe(self._loop.stop)
        self._thread.join(timeout=2)
        self._loop.close()


def demo_background_loop():
    bg = BackgroundLoop()

    async def fetch(url_id: int, delay: float) -> str:
        await asyncio.sleep(delay)
        return f"fetched url-{url_id} in {delay:.2f}s"

    # Submit coroutines from the main (synchronous) thread.
    futures = [bg.submit(fetch(i, 0.05)) for i in range(5)]

    # Block in the main thread until all results are ready.
    results = [f.result(timeout=2) for f in futures]
    for r in results:
        print(f"[bg loop] {r}")

    bg.shutdown()


# ── B. Multiple threads each running their own event loop ────────────────────
#
# Each thread must create its own loop; loops are NOT thread-safe.
# Use this when you want isolated async contexts per thread.

def demo_per_thread_loop():
    results = []
    lock = threading.Lock()

    def run_in_thread(thread_id: int):
        async def work():
            await asyncio.sleep(0.03)
            return f"thread-{thread_id} result"

        # Each thread creates and owns its loop.
        result = asyncio.run(work())
        with lock:
            results.append(result)

    threads = [threading.Thread(target=run_in_thread, args=(i,)) for i in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    for r in results:
        print(f"[per-thread loop] {r}")


# ── C. asyncio.to_thread — run blocking code inside an async program ─────────
#
# to_thread(fn, *args) runs fn in the default ThreadPoolExecutor and
# returns an awaitable. Keeps the event loop unblocked.

async def demo_to_thread():
    def cpu_bound(n: int) -> int:
        total = 0
        for i in range(n):
            total += i * i
        return total

    # Run two blocking calls concurrently without freezing the loop.
    r1, r2 = await asyncio.gather(
        asyncio.to_thread(cpu_bound, 100_000),
        asyncio.to_thread(cpu_bound, 200_000),
    )
    print(f"[to_thread] cpu_bound(100k)={r1}, cpu_bound(200k)={r2}")


# ── D. run_coroutine_threadsafe in detail ─────────────────────────────────────
#
# This is the *only* safe way to push a coroutine into a running loop
# from a different thread.  It returns a concurrent.futures.Future,
# not an asyncio.Future — so you can call .result() from any thread.

def demo_run_coroutine_threadsafe():
    loop = asyncio.new_event_loop()
    thread = threading.Thread(target=loop.run_forever, daemon=True)
    thread.start()

    async def say(msg: str, delay: float) -> str:
        await asyncio.sleep(delay)
        return msg

    # Submit from the main thread
    fut1 = asyncio.run_coroutine_threadsafe(say("hello", 0.05), loop)
    fut2 = asyncio.run_coroutine_threadsafe(say("world", 0.02), loop)

    # .result() blocks the calling thread until done
    print(f"[threadsafe] fut2={fut2.result(timeout=1)}")  # faster, arrives first
    print(f"[threadsafe] fut1={fut1.result(timeout=1)}")

    loop.call_soon_threadsafe(loop.stop)
    thread.join(timeout=1)
    loop.close()


# ── E. Producer–consumer: sync producer → async consumer ─────────────────────
#
# A common real-world pattern: a synchronous source (e.g., a webhook server)
# puts items on a queue; an async consumer processes them.

def demo_producer_consumer():
    import queue as sync_queue

    q: sync_queue.Queue = sync_queue.Queue()
    DONE = object()          # sentinel value

    async def async_consumer(loop):
        while True:
            # Non-blocking get via to_thread so we don't block the event loop
            item = await asyncio.to_thread(q.get)
            if item is DONE:
                break
            print(f"[prod-cons] consumed: {item}")
            q.task_done()

    def sync_producer():
        for i in range(5):
            time.sleep(0.02)
            q.put(f"item-{i}")
        q.put(DONE)

    # Start the background async loop
    loop = asyncio.new_event_loop()
    bg = threading.Thread(target=loop.run_forever, daemon=True)
    bg.start()

    consumer_fut = asyncio.run_coroutine_threadsafe(async_consumer(loop), loop)

    # Producer runs on the main thread (simulates sync ingestion)
    sync_producer()

    consumer_fut.result(timeout=5)   # wait for consumer to drain
    loop.call_soon_threadsafe(loop.stop)
    bg.join(timeout=1)
    loop.close()


# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== A. Event loop in a background thread ===")
    demo_background_loop()

    print("\n=== B. Per-thread event loops ===")
    demo_per_thread_loop()

    print("\n=== C. asyncio.to_thread ===")
    asyncio.run(demo_to_thread())

    print("\n=== D. run_coroutine_threadsafe ===")
    demo_run_coroutine_threadsafe()

    print("\n=== E. Sync producer → async consumer ===")
    demo_producer_consumer()
