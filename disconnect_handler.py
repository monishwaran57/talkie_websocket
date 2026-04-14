from mongodb import db

def handle_disconnect(event, context):
    connection_id = event["requestContext"]["connectionId"]

    db.connections.delete_one({
        "connection_id": connection_id
    })

    return {"statusCode": 200}