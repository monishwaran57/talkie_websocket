from jose import jwt
import os
from mongodb import db

COGNITO_APP_CLIENT_ID = os.getenv("COGNITO_APP_CLIENT_ID")
COGNITO_ISSUER = f"https://cognito-idp.{os.getenv("COGNITO_REGION")}.amazonaws.com/{os.getenv("COGNITO_USER_POOL_ID")}"
JWKS_URL = f"{COGNITO_ISSUER}/.well-known/jwks.json"

import requests
from functools import lru_cache

@lru_cache()
def get_jwks():
    return requests.get(JWKS_URL).json()

def get_public_key(token):
    headers = jwt.get_unverified_header(token)
    kid = headers["kid"]

    jwks = get_jwks()

    for key in jwks["keys"]:
        if key["kid"] == kid:
            return key

    raise Exception("Public key not found")


async def handle_connect(event, context):
    query = event.get("queryStringParameters") or {}
    token = query.get("token")

    if not token:
        return {"statusCode": 401}

    try:
        public_key = get_public_key(token)

        payload = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            audience=COGNITO_APP_CLIENT_ID,
            issuer=COGNITO_ISSUER,
        )

        user_id = payload["sub"]
        connection_id = event["requestContext"]["connectionId"]
        print("......going to store")
        # Store in MongoDB
        new_conn = await db.connections.insert_one({
            "user_id": user_id,
            "connection_id": connection_id
        })


        print("new_conn", str(new_conn.inserted_id))

        return {"statusCode": 200}

    except Exception as e:
        print("excepiton.........", str(e))
        return {"statusCode": 401}