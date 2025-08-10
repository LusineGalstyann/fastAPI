# common/auth_utils.py
from fastapi import Request, HTTPException
import httpx
from common import schemas

USER_SERVICE_URL = "http://user-service:8000"

async def get_current_user_from_user_service(request: Request) -> schemas.UserOut:
    token = request.headers.get("Authorization")
    if not token:
        raise HTTPException(status_code=401, detail="Authorization header missing")

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{USER_SERVICE_URL}/verify-token",
                headers={"Authorization": token}
            )
            if response.status_code != 200:
                raise HTTPException(status_code=401, detail="Invalid token")
            return schemas.UserOut(**response.json())
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="User service unavailable")
