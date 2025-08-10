from fastapi import FastAPI
from post_service.routers import post
from common.database import init_db
from fastapi.openapi.utils import get_openapi
import os

init_db()
app = FastAPI()

app.include_router(post.router)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="Post Service",
        version="1.0.0",
        description="Handles post operations",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer"
        }
    }
    for path in openapi_schema["paths"].values():
        for operation in path.values():
            operation.setdefault("security", []).append({"BearerAuth": []})

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


@app.get("/")
def read_root():
    return {"pod_name": os.environ.get("HOSTNAME")}
