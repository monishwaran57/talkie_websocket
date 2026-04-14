from connect_handler import handle_connect
from disconnect_handler import handle_disconnect
from message_handler import handle_message


def handler(event, context):
    route = event["requestContext"]["routeKey"]

    if route == "$connect":
        return handle_connect(event, {})

    elif route == "$disconnect":
        return handle_disconnect(event, {})

    elif route == "sendMessage":
        return handle_message(event, {})

    else:
        return {"statusCode": 400}


