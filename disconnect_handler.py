from mongodb import db

async def handle_disconnect(event, context):
    connection_id = event["requestContext"]["connectionId"]
    print("......1")
    await db.connections.delete_one({
        "connection_id": connection_id
    })
    print("..2")

    return {"statusCode": 200}


