import asyncio


async def fetch_data(delay):
    print("Fetching data...")
    await asyncio.sleep(delay)
    print("Data fetched")
    return {"data": "Some data"}

# Coroutine function
async def main():
    print("Start of main coroutine")
    # We only created the coroutine object here.
    # It doesn't get executed until we await.
    task1 = fetch_data(2)
    print("End of main coroutine")
    # Coroutine object gets executed only here.
    result1 = await task1
    print(f"Received result1: {result1}")

    # This coroutine finishes only after the previous coroutine finishes execution.
    # We don't get much concurrency benefits be await one after another.
    # Use tasks to run multiple coroutines concurrently.
    task2 = fetch_data(2)
    result2 = await task2
    print(f"Recevied result2: {result2}")

# When you run a coroutine, you get a coroountine objec.t
# You pass this coroutine object to asyncio.run
# Couroutine object needs to be awaited. Or alternately, we can use asyncio.run
# We can await a coroutine only inside an asynchronous function

asyncio.run(main())