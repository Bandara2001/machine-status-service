import firebase_admin

from firebase_admin import credentials
from firebase_admin import auth

from fastapi import Header, HTTPException



if not firebase_admin._apps:

    firebase_admin.initialize_app()



def verify_token(
    authorization: str = Header(None)
):

    if not authorization:

        raise HTTPException(
            status_code=401,
            detail="Missing token"
        )


    try:

        token = authorization.split(" ")[1]


        decoded = auth.verify_id_token(
            token
        )


        return decoded


    except Exception:

        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )