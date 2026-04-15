import asyncio

# Event lets us to be able to do some simple synchronization
# We can basically lock some areas of the code until some event happens

async def waiter(event):
    print("Waiting for the event to be set")
    # Wait the event to be set.
    await event.wait()
    print("event has been set, continuing execution")

async def setter(event):
    await asyncio.sleep(2)
    event.set()
    print("event has been set!")

async def main():
    event = asyncio.Event()
    await asyncio.gather(waiter(event), setter(event))

asyncio.run(main())
