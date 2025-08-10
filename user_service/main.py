from fastapi import FastAPI
from user_service.routers import user, auth
from common.database import init_db
from fastapi.middleware.cors import CORSMiddleware

init_db()
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# models.Base.metadata.create_all(bind=engine)

app = FastAPI()
security = HTTPBearer()
app.include_router(auth.router)
app.include_router(user.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or specify frontend domain(s)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "User Service Running"}
