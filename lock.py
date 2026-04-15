import asyncio

# A shared variable.
# We need to make sure no two co-routines are working on this at the same time
# In reality, this could be a shared file, etc.
shared_resource = 0

# An asyncio lock
lock = asyncio.Lock()

async def modify_shared_resource():
    global shared_resource
    # We are acquiring the lock with "async with lock". This is an asynchronous context manager.  
    # Checks if any other coroutine is using the lock. It will wait until no other coroutine is using this lock.
    async with lock:
        # Critical section starts
        print(f"Resource before modification: {shared_resource}")
        shared_resource += 1
        await asyncio.sleep(1)
        print(f"Resource after modification: {shared_resource}")
        # Critical section ends

async def main():
    await asyncio.gather(*(modify_shared_resource() for _ in range(5)))

asyncio.run(main())