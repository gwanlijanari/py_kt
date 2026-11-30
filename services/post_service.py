from models import Post
from schemas import PostCreate
from sqlalchemy import select
from sqlalchemy.orm import Session


def create_post(db: Session, data: PostCreate, user_id: int) -> Post:
  new_post = Post(content=data.content, user_id=user_id)
  db.add(new_post)
  db.commit()
  db.refresh(new_post)
  return new_post


def get_all_posts(db: Session) -> list[Post]:
  return list(db.scalars(select(Post)).all())


def get_post_by_id(db: Session, post_id: int) -> Post | None:
  return db.scalar(select(Post).where(Post.id == post_id))


def delete_post(db: Session, post: Post) -> None:
  db.delete(post)
  db.commit()
