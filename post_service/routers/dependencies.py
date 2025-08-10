import httpx
from fastapi import Request, HTTPException, Depends
from typing import Optional

USER_SERVICE_URL = "http://user_service:8000"

# Optional version for public routes like GET /posts
async def verify_user_token_optional(request: Request) -> Optional[dict]:
    token = request.headers.get("Authorization")
    if not token:
        return None

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{USER_SERVICE_URL}/users/verify-token",
                headers={"Authorization": token}
            )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError:
        return None

# Strict version for protected routes like POST /posts
async def verify_user_token_strict(request: Request) -> dict:
    token = request.headers.get("Authorization")
    if not token:
        raise HTTPException(status_code=401, detail="Authorization header missing")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{USER_SERVICE_URL}/users/verify-token",
                headers={"Authorization": token}
            )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError:
        raise HTTPException(status_code=401, detail="Invalid token")
