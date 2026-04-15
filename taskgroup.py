import asyncio


async def fetch_data(id, sleep_time):
    print(f"Coroutine {id} starting to fetch data")
    await asyncio.sleep(sleep_time)
    return {"id": id, "data": f"Sample data from coroutine {id}"}

# Coroutine function
async def main():
    # This is a better way of handling a group of tasks than gather function.
    # This does better error handling.
    # If any of the tasks in the task group fails, it will automatically cancel all the other other tasks.
    tasks = []
    # "Async with" is used here. This is a context manager.
    async with asyncio.TaskGroup() as tg:
        for i, sleep_time in enumerate([2, 1, 3], start=1):
            task = tg.create_task(fetch_data(i, sleep_time))
            tasks.append(task)
    # By this time, all the above tasks are already executed.
    print("Tasks executed")
    results = [task.result() for task in tasks]
    for result in results: 
        print(f"Received result: {result}")

asyncio.run(main())