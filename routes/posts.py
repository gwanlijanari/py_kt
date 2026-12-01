from celery_app import notify_new_post
from database import get_session
from dependencies import get_current_user
from fastapi import APIRouter, Depends, HTTPException, status
from models import User, UserRole
from schemas import PostCreate, PostResponse
from services import post_service
from sqlalchemy.orm import Session

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.post("/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def post_create(
    data: PostCreate,
    db: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    post = post_service.create_post(db, data, current_user.id)
    task = notify_new_post.delay(current_user.email, post.id)

    return PostResponse(id=post.id, content=post.content, user_id=post.user_id, task_id=task.id)


@router.get("/", response_model=list[PostResponse])
def get_posts(db: Session = Depends(get_session)):
    return post_service.get_all_posts(db)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def post_delete(
    post_id: int,
    db: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    post = post_service.get_post_by_id(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="не нашел")

    if (
        post.user_id != current_user.id
        and current_user.role != UserRole.ADMIN
        and current_user.role != UserRole.MODERATOR
    ):
        raise HTTPException(status_code=403, detail="нет прав")

    post_service.delete_post(db, post)
