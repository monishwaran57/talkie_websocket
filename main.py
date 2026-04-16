from connect_handler import handle_connect
from disconnect_handler import handle_disconnect
from message_handler import handle_message


async def route_handler(event, context):
    route = event["requestContext"]["routeKey"]

    if route == "$connect":
        return await handle_connect(event, {})

    elif route == "$disconnect":
        return await handle_disconnect(event, {})

    elif route == "sendMessage":
        return await handle_message(event, {})

    else:
        return {"statusCode": 400}

import asyncio

def handler(event, context):
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    return loop.run_until_complete(route_handler(event, context))


