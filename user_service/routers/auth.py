from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from common import models, database
from common.schemas import UserOut
from user_service.routers import oauth2
from common.security import verify_password  # ✅ Fixed
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from user_service.routers.oauth2 import get_current_user

router = APIRouter(tags=['Authentication'])

@router.post('/login')
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.email == user_credentials.username).first()

    if not user or not verify_password(user_credentials.password, user.password):  # ✅ Use shared utility
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")

    access_token = oauth2.create_access_token(data={"user_id": user.id})
    return {'access_token': access_token, "token_type": "bearer"}

@router.get("/verify-token", response_model=UserOut)
def verify_token(current_user: UserOut = Depends(get_current_user)):
    return current_user
