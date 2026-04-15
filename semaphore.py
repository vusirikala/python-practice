import asyncio

# Semaphore is similar to a lock. 
# But it allows multiple coroutines to have access to the same object at the same time. 
# But we can decide how many we want that to be.
# We can use it when we want to be able to send upto a fixed number of network requests.

async def access_resource(semaphore, resource_id):
    async with semaphore:
        # Simulate accessing a limited resource
        print(f"Accessing resource {resource_id}")
        await asyncio.sleep(1)
        print(f"Releasing resource {resource_id}")

async def main():
    semaphore = asyncio.Semaphore(2) # Allow 2 concurrent accesses
    await asyncio.gather(*(access_resource(semaphore, i) for i in range(5)))


asyncio.run(main())