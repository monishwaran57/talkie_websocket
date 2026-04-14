import jwt
import os
from mongodb import db


def handle_connect(event, context):
    query = event.get("queryStringParameters") or {}
    token = query.get("token")

    if not token:
        return {"statusCode": 401}

    try:
        payload = jwt.decode(
            token,
            os.getenv("JWT_SECRET"),
            algorithms=[os.getenv("JWT_ALGORITHM")]
        )

        user_id = payload["sub"]
        connection_id = event["requestContext"]["connectionId"]

        # Store in MongoDB
        db.connections.insert_one({
            "user_id": user_id,
            "connection_id": connection_id
        })

        return {"statusCode": 200}

    except Exception as e:
        return {"statusCode": 401}