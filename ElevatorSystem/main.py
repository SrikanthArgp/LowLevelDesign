import asyncio

from building import Building
from models import Request


async def main():
    num_floors    = 10
    num_elevators = 2
    capacity      = 8

    building = Building(num_floors, num_elevators, capacity)
    tasks = await building.start()

    users = [
        Request("Alice",   2, 8),
        Request("Bob",     5, 1),
        Request("Charlie", 8, 3),
        Request("David",   1, 9),
        Request("Eve",     9, 2),
        Request("Frank",   3, 7),
    ]

    for user in users:
        print(f"\n[Request] {user}")
        building.request(user)
        await asyncio.sleep(1)

    print("\n--- All requests submitted. Waiting for completion... ---\n")

    while not building.all_done():
        building.reassign_pending()
        await asyncio.sleep(0.5)

    building.stop()
    await asyncio.gather(*tasks)
    print("\nSimulation complete.")


if __name__ == "__main__":
    asyncio.run(main())
