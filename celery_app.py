import os
from celery import Celery
import time
import os

CELERY_BROKER = os.getenv("CELERY_BROKER")

celery_app = Celery(
    "tasks", broker=CELERY_BROKER, backend=CELERY_BROKER
)


@celery_app.task
def send_welcome_email(email):
    time.sleep(10)
    print(f"Письмо отправили на {email}")

@celery_app.task
def notify_new_post(email: str, post_id: int):
  time.sleep(3)
  print(f"{email} запостил {post_id}")
  return f"айди поста: {post_id},  автор {email} "
