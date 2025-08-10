from fastapi import Depends, APIRouter, Query, status
from common import schemas, models
from sqlalchemy.orm import Session
from common.database import get_db
from typing import List, Optional, Union
import os
from datetime import datetime
from common.db_utils import handle_post_operation
from .dependencies import verify_user_token_strict, verify_user_token_optional

print("DEBUG - get_db type in post.py:", type(get_db))

router = APIRouter(prefix="/posts", tags=['Posts'])


@router.get("/")
def read_root():
    return {"pod_name": os.environ.get("HOSTNAME")}


@router.get("/{id}", response_model=schemas.Post)
def get_post(id: int, db: Session = Depends(get_db)):
    return handle_post_operation("get_by_id", db=db, post_id=id)


@router.get("/", response_model=List[Union[schemas.Post, schemas.PostPublic]])
async def get_posts(
        db: Session = Depends(get_db),
        title: Optional[str] = Query(None),
        published: Optional[bool] = Query(None),
        created_after: Optional[datetime] = Query(None),
        current_user: Optional[dict] = Depends(verify_user_token_optional),  # ✅ token from user_service
):
    query = db.query(models.Post)

    if title:
        query = query.filter(models.Post.title.ilike(f"%{title}%"))
    if published is not None:
        query = query.filter(models.Post.published == published)
    if created_after:
        query = query.filter(models.Post.created_at > created_after)

    posts = query.all()

    if current_user:
        return [schemas.Post.model_validate(p) for p in posts]
    else:
        return [schemas.PostPublic.model_validate(p) for p in posts]


@router.post("/", response_model=schemas.Post)
async def create_post(
        post: schemas.PostCreate,
        db: Session = Depends(get_db),
        user=Depends(verify_user_token_strict)
):
    new_post = models.Post(
        title=post.title,
        content=post.content,
        published=post.published
    )
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post  # ✅ return saved instance, not raw input


@router.put("/{id}", response_model=schemas.Post)
def update_post(id: int, post: schemas.PostCreate, db: Session = Depends(get_db)):
    return handle_post_operation("update", db=db, post_id=id, payload=post)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db)):
    handle_post_operation("delete", db=db, post_id=id)
    return
