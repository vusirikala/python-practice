
# Python's modern approach to asynchronous programming.
# Asyncio is good for I/O bound tasks just like threading.
# But it uses a different model. Instead of threads, it uses a single thread with an event loop
# that manages multiple coroutines.
# Key advantage is that it is more efficient than threading for I/O bound tasks. 
# It doesn't have the overhead of creating and managing threads. 
# It can handle thousands of concurrent operations with minimal resource usage.
# The tradeoff is that you need to use async, await syntax.
# Asyncio is good for webscraping, API calls, and any scenario where you are waiting for network or I/O.


# Threading is good for Blocking libraries — the bottleneck is that the library itself is synchronous. 
# You need a real OS thread so the blocking call releases the GIL and lets other threads run. 
# asyncio's single thread can't help you here.

# Asyncio is good for High-concurrency I/O — the bottleneck is the sheer number of simultaneous waits (sockets, timers). 
# OS threads are too heavy to create one per connection. asyncio's event loop tracks all those waits for pennies.

import asyncio
import time

async def do_async_work(task_id: int, duration: float = 0.1) -> str:
    # Instead of using time.sleep, we use asyncio.sleep, which is non blocking
    # It allows other coroutines to run while we are waiting.
    await asyncio.sleep(duration)
    return f"Task {task_id} completed"

async def run_asyncio(tasks: int = 5) -> list[str]:
    task_list = [do_async_work(i, 0.1) for i in range(tasks)]
    results = await asyncio.gather(*task_list)
    return list(results)

if __name__ == "__main__":
    start_time = time.perf_counter()
    results =  asyncio.run(run_asyncio(tasks=5))
    elapsed_time = time.perf_counter() - start_time

    print("Asyncio results:")
    for result in results:
        print(f"    {result}")
    
    print(f"\n Total time: {elapsed_time:.2f} seconds")
    