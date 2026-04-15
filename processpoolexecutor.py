
# Threading creates separate threads that share the same memory space.
# Multiprocessing creates separate processes each with its own memory space. Each process has its own GIL.
# Multiprocessing lets you run the processes truly in parallel. This is ideal for CPU bound tasks.
# The tradeoff is that it uses more memory than threading.
# You can't share variables between processes. You need to use special mechanisms like queues or shared memory.

import time
from concurrent.futures import ProcessPoolExecutor, as_completed

def do_cpu_work(task_id: int, iterations = 1000000) -> str:
    result = 0
    for i in range(iterations):
        result += i * i
    return f"Task {task_id} completed (result: {result})"

def run_sync(tasks: int = 5) -> list[str]:
    results: list[str] = []

    for i in range(tasks):
        result = do_cpu_work(i)
        results.append(result)
    return results

def run_multiprocessing(tasks: int = 5, max_workers = 5) -> list[str]:
    results: list[str] = []
    with ProcessPoolExecutor(max_workers = max_workers) as executor:
        futures = [executor.submit(do_cpu_work, i, 100000) for i in range(tasks)]

        for future in as_completed(futures):
            result = future.result()
            results.append(result)
        return results




if __name__ == "__main__":
    start_time = time.perf_counter()
    results = run_sync(tasks = 5)
    elapsed_time = time.perf_counter() - start_time
    print("Synchronous results: ")
    for result in results:
        print(f" {result}")
    print(f"\n Total time: {elapsed_time:.2f}s")

    start_time = time.perf_counter()
    results = run_multiprocessing(tasks = 5)
    elapsed_time = time.perf_counter() - start_time
    print("Multiprocessing results: ")
    for result in results:
        print(f" {result}")
    print(f"\n Total time: {elapsed_time:.2f}s")
    