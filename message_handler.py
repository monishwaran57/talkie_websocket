import json
import boto3
from datetime import datetime
from mongodb import db
import os

apigw = boto3.client(
    "apigatewaymanagementapi",
    endpoint_url="https://YOUR_API_ID.execute-api.REGION.amazonaws.com/STAGE",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("AWS_SECRET_KEY")
)

def handle_message(event, context):
    body = json.loads(event["body"])

    sender_connection_id = event["requestContext"]["connectionId"]

    # 1. Get sender user_id
    sender = db.connections.find_one({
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

    db.messages.insert_one(msg_doc)

    # 3. Find receiver connection
    receiver = db.connections.find_one({
        "user_id": receiver_id
    })

    if receiver:
        try:
            apigw.post_to_connection(
                ConnectionId=receiver["connection_id"],
                Data=json.dumps(msg_doc, default=str)
            )
        except Exception as e:
            # Handle stale connection
            db.connections.delete_one({
                "connection_id": receiver["connection_id"]
            })

    return {"statusCode": 200}