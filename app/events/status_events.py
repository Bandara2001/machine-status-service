import asyncio


clients = []


async def send_status_update(data):

    for queue in clients.copy():

        await queue.put(data)



def add_client():

    queue = asyncio.Queue()

    clients.append(queue)

    return queue



def remove_client(queue):

    if queue in clients:

        clients.remove(queue)