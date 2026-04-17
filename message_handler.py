import json
import boto3
from datetime import datetime

from motor.motor_asyncio import AsyncIOMotorClient
import os

client = AsyncIOMotorClient(os.getenv("MONGO_URI"))
db = client[os.getenv("MONGO_DB_NAME", "misc")]

apigw = boto3.client(
    "apigatewaymanagementapi",
    endpoint_url=os.getenv("WEBSOCKET_ENDPOINT"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY1"),
    aws_secret_access_key=os.getenv("AWS_SECRET_KEY1")
)

async def handle_message(event, context):
    body = json.loads(event["body"])

    sender_connection_id = event["requestContext"]["connectionId"]

    # 1. Get sender user_id
    sender = await db.connections.find_one({
        "connection_id": sender_connection_id
    })

    if not sender:
        return {"statusCode": 400}

    sender_id = sender["user_id"]

    receiver_id = body["receiver_id"]
    message = body["message"]

    # 2. Save message (same as your code)
    msg_doc = {
        "sender_id": sender_id,
        "receiver_id": receiver_id,
        "message": message,
        "timestamp": datetime.utcnow(),
        "status": "sent"
    }

    await db.messages.insert_one(msg_doc)

    # 3. Find receiver connection
    receiver = await db.connections.find_one({
        "user_id": receiver_id
    })

    if receiver:
        try:
            print("going to send message.....................")
            msg_dict = {**msg_doc, "timestamp": str(msg_doc["timestamp"]), "_id": str(msg_doc["_id"])}
            apigw.post_to_connection(
                ConnectionId=receiver["connection_id"],
                Data=json.dumps(msg_dict, default=str)
            )
        except Exception as e:
            # Handle stale connection
            print("exceptoin while sending message", str(e))
            await db.connections.delete_one({
                "connection_id": receiver["connection_id"]
            })

    return {"statusCode": 200}