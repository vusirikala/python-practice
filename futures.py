
# Future is a promise of a future result.
# You're not generally expected to write futures on your own.
# These are generally used in lower level libraries. 
import asyncio

async def set_future_result(future, value):
    await asyncio.sleep(2)
    # Set the result of the future
    future.set_result(value)
    print(f"Set the future's result to: {value}")

async def main():
    # Create a future object
    # Get an event loop
    loop = asyncio.get_running_loop()
    future = loop.create_future()

    # Schedule setting the future's result
    asyncio.create_task(set_future_result(future, "Future result is empty"))

    # Wait for the future's result
    # We didn't wait for the task to finish. We awaited for the future.
    # We are just waiting for a value. We are not waiting for the entire task to finish.
    result = await future
    print(f"Received the future's result: {result}")

asyncio.run(main())