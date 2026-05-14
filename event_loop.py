
# Event Loop in Python asyncio
#
# The event loop is the core of asyncio. It:
#   1. Maintains a queue of ready callbacks
#   2. Polls I/O selectors (sockets, files) for events
#   3. Runs coroutines step-by-step until each `await` suspends them
#   4. Wakes suspended coroutines when their I/O or timer fires
#
# Lifecycle:
#   asyncio.run()   → creates a NEW loop, runs coroutine, closes loop
#   get_event_loop()→ returns the running loop (or creates one if none in main thread)
#   new_event_loop()→ always creates a fresh loop (use in threads)
#   set_event_loop()→ registers a loop as the current loop for this thread

import asyncio
import time


# ── 1. Manual loop control (lower-level than asyncio.run) ────────────────────
#
# asyncio.run() is the recommended way, but understanding the manual form
# shows what asyncio.run() does under the hood.

def demo_manual_loop():
    async def greet(name: str, delay: float) -> str:
        await asyncio.sleep(delay)
        return f"Hello, {name}!"

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        # run_until_complete blocks the *calling thread* until the coroutine finishes.
        result = loop.run_until_complete(greet("Alice", 0.05))
        print(f"[manual loop] {result}")
    finally:
        loop.close()


# ── 2. Scheduling callbacks with call_soon / call_later / call_at ─────────────
#
# These schedule plain (non-async) callables on the loop.
# call_soon  → run on the next iteration of the loop
# call_later → run after `delay` seconds
# call_at    → run at an absolute loop.time() timestamp

def demo_scheduling():
    async def main():
        loop = asyncio.get_event_loop()
        results = []

        loop.call_soon(lambda: results.append("call_soon: ran immediately"))
        loop.call_later(0.05, lambda: results.append("call_later: ran after 50 ms"))
        loop.call_at(
            loop.time() + 0.10,
            lambda: results.append("call_at: ran at loop.time()+0.10")
        )

        # Give the scheduled callbacks time to fire.
        await asyncio.sleep(0.15)

        for r in results:
            print(f"[scheduling] {r}")

    asyncio.run(main())


# ── 3. run_until_complete vs run_forever / stop ──────────────────────────────
#
# run_forever() keeps the loop alive indefinitely.
# loop.stop() schedules a stop; the loop exits after the current iteration.
# Useful when you want to drive the loop from the outside (e.g., from a thread).

def demo_run_forever():
    loop = asyncio.new_event_loop()

    async def task():
        await asyncio.sleep(0.05)
        print("[run_forever] task finished, stopping loop")
        loop.stop()          # signals the loop to exit after this iteration

    loop.run_until_complete(asyncio.sleep(0))  # prime the loop
    loop.create_task(task())                   # schedule task without awaiting
    loop.run_forever()                         # blocks until loop.stop() is called
    loop.close()


# ── 4. Introspecting the running loop ────────────────────────────────────────
#
# asyncio.get_running_loop() is only valid *inside* a coroutine.
# asyncio.get_event_loop() works outside too (deprecated for creating loops).

async def demo_loop_info():
    loop = asyncio.get_running_loop()
    print(f"[loop info] loop type : {type(loop).__name__}")
    print(f"[loop info] loop.time(): {loop.time():.4f} s  (monotonic clock)")
    print(f"[loop info] is_running : {loop.is_running()}")


# ── 5. Creating and cancelling tasks ─────────────────────────────────────────
#
# Tasks wrap coroutines so the loop runs them concurrently.
# Unlike bare `await`, creating a Task lets other coroutines interleave.

async def demo_tasks():
    async def worker(n: int) -> str:
        await asyncio.sleep(0.05)
        return f"worker-{n} done"

    # schedule all workers; they run concurrently
    tasks = [asyncio.create_task(worker(i)) for i in range(4)]

    # cancel the last one before it completes
    tasks[-1].cancel()

    results = []
    for t in tasks:
        try:
            results.append(await t)
        except asyncio.CancelledError:
            results.append(f"{t.get_name()} was cancelled")

    for r in results:
        print(f"[tasks] {r}")


# ── 6. loop.run_in_executor — offload blocking calls ─────────────────────────
#
# CPU-bound or blocking-I/O code would freeze the event loop.
# run_in_executor() runs it in a thread (or process) pool and returns a Future.
# The event loop stays responsive while the blocking call runs elsewhere.

async def demo_run_in_executor():
    import concurrent.futures

    def blocking_io(n: int) -> str:
        time.sleep(0.05)          # blocks the OS thread, not the event loop
        return f"blocking result {n}"

    loop = asyncio.get_running_loop()

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = [
            loop.run_in_executor(pool, blocking_io, i)
            for i in range(3)
        ]
        results = await asyncio.gather(*futures)

    for r in results:
        print(f"[executor] {r}")


# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== 1. Manual loop control ===")
    demo_manual_loop()

    print("\n=== 2. Scheduling callbacks ===")
    demo_scheduling()

    print("\n=== 3. run_forever / loop.stop ===")
    demo_run_forever()

    print("\n=== 4. Loop introspection ===")
    asyncio.run(demo_loop_info())

    print("\n=== 5. Tasks + cancellation ===")
    asyncio.run(demo_tasks())

    print("\n=== 6. run_in_executor ===")
    asyncio.run(demo_run_in_executor())
