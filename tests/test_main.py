from celery_app import celery_app
from database import Base, get_session
from fastapi.testclient import TestClient
from main import app
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

celery_app.conf.task_always_eager = True

SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_session] = override_get_session


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def test_register_and_login():
    res = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "password123"},
    )
    assert res.status_code in (200, 201)

    login_res = client.post(
        "/auth/login",
        data={"username": "test@example.com", "password": "password123"},
    )
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()


def test_posts_crud():
    client.post(
        "/auth/register",
        json={"email": "author@example.com", "password": "password123"},
    )
    login_res = client.post(
        "/auth/login",
        data={"username": "author@example.com", "password": "password123"},
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    create_res = client.post("/posts/", json={"content": "test post"}, headers=headers)
    assert create_res.status_code == 201
    post_data = create_res.json()
    assert post_data["content"] == "test post"

    get_res = client.get("/posts/")
    assert get_res.status_code == 200
    assert len(get_res.json()) == 1

    del_res = client.delete(f"/posts/{post_data['id']}", headers=headers)
    assert del_res.status_code == 204


def test_create_post_unauthorized():
    res = client.post("/posts/", json={"content": "нет токена"})
    assert res.status_code == 401
