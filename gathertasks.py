import asyncio


async def fetch_data(id, sleep_time):
    print(f"Coroutine {id} starting to fetch data")
    await asyncio.sleep(sleep_time)
    return {"id": id, "data": f"Sample data from coroutine {id}"}

# Coroutine function
async def main():
    # Run coroutines concurrently and gather their return values 
    # Gather is not that great at error handling. 
    # If one of the coroutines fail, it will not automatically cancel the other coroutine runs.
    # If an error occurs in one of the coroutines, you could get weird state in your application if you not doing error handling properly
    results = await asyncio.gather(fetch_data(1, 2), fetch_data(2, 1), fetch_data(3, 3))
    for result in results: 
        print(f"Received result: {result}")

asyncio.run(main())