import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def do_work(task_id: int, duration: float = 0.1) -> str:
    time.sleep(duration)
    return f"Task {task_id} completed"

def run_sync(tasks: int = 5) -> list[str]:
    results: list[str] = []

    for i in range(tasks):
        result = do_work(i, duration = 0.1)
        results.append(result)
    return results

# Threading is really beneficital for IO bound tasks. Eg: Network requests, file operations or waiting for other resources
# When a thread is waiting for I/O, it releases the GIL allowing other threads to run.
# Python doesn't truly run threads in parallel.
# Python threading doesn't really benefit much for compute bound tasks
def run_threading(tasks: int = 5, max_workers = 5) -> list[str]:
    results: list[str] = []
    
    # Threadpoolexecutor handles all the thread management automatically
    # context manager ensures that the threads are properly cleaned up when we are done
    with ThreadPoolExecutor(max_workers = max_workers) as executor:
        futures = [executor.submit(do_work, i, 0.01) for i in range(tasks)]
    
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
    results = run_threading(tasks = 5)
    elapsed_time = time.perf_counter() - start_time
    print("Threading results: ")
    for result in results:
        print(f" {result}")
    print(f"\n Total time: {elapsed_time:.2f}s")
    
