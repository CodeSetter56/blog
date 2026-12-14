import datetime
from typing import Annotated

from fastapi import Depends, FastAPI,HTTPException, Request,status
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.orm import Session


from starlette.exceptions import HTTPException as StarletteHTTPException

from .db import Base, engine, get_db
from .models import User, Post
from .schemas import PostCreate, PostResponse, PostUpdate, UserCreate, UserResponse, UserUpdate

Base.metadata.create_all(bind=engine) # create tables if they don't exist

app = FastAPI()

app.mount("/media", StaticFiles(directory="media"), name="media")

@app.get("/")
def home():
    return {"message": "hello world"}


@app.post("/api/users",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Annotated[Session, Depends(get_db)]): # dependency injection for db session
    res = db.execute(select(User).where(User.username == user.username))
    if res.scalar_one_or_none(): # existing user
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=f"Username {user.username} already exists")
    
    res = db.execute(select(User).where(User.email == user.email))
    if res.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=f"Email {user.email} already exists")

    new_user = User(**user.model_dump()) 
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user 

@app.patch("/api/users/{user_id}",response_model=UserResponse)
def update_user(user_id: int, user: UserUpdate, db: Annotated[Session, Depends(get_db)]):
    res = db.execute(select(User).where(User.id == user_id))
    existing_user = res.scalar_one_or_none()
    if not existing_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"user_id {user_id} not found")
    
    if user.username is not None and user.username != existing_user.username:
        res = db.execute(select(User).where(User.username == user.username))
        if res.scalar_one_or_none(): 
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=f"Username {user.username} already exists")
    
    if user.email is not None and user.email != existing_user.email:
        res = db.execute(select(User).where(User.email == user.email))
        if res.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=f"Email {user.email} already exists")

    for key, value in user.model_dump(exclude_unset=True).items():
        setattr(existing_user, key, value)

    db.commit()
    db.refresh(existing_user)

    return existing_user

@app.get("/api/users",response_model=list[UserResponse])
def get_users(db: Annotated[Session, Depends(get_db)]):
    res = db.execute(select(User))
    users = res.scalars().all()

    return users

@app.get("/api/users/{user_id}",response_model=UserResponse)
def get_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    res = db.execute(select(User).where(User.id == user_id))
    user = res.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"user_id {user_id} not found")
    
    return user

@app.get("/api/users/{user_id}/posts",response_model=list[PostResponse])
def get_user_posts(user_id: int, db: Annotated[Session, Depends(get_db)]):
    res = db.execute(select(User).where(User.id == user_id))
    user = res.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"user_id {user_id} not found")
    
    return user.posts

@app.delete("/api/users/{user_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    res = db.execute(select(User).where(User.id == user_id))
    user = res.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"user_id {user_id} not found")

    db.delete(user)
    db.commit()


@app.post("/api/posts",response_model=PostResponse,status_code=status.HTTP_201_CREATED)
def create_post(post: PostCreate, db: Annotated[Session, Depends(get_db)]):
    res = db.execute(select(User).where(User.id == post.user_id))
    if not res.scalar_one_or_none(): # user not found
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"user_id {post.user_id} not found")

    new_post = Post(**post.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    
    return new_post

@app.patch("/api/posts/{post_id}",response_model=PostResponse)
def update_post(post_id: int, post: PostUpdate, db: Annotated[Session, Depends(get_db)]):
    res = db.execute(select(Post).where(Post.id == post_id))
    existing_post = res.scalar_one_or_none()
    if not existing_post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post_id {post_id} not found")

    for key, value in post.model_dump(exclude_unset=True).items():
        setattr(existing_post, key, value)

    db.commit()
    db.refresh(existing_post)

    return existing_post

@app.get("/api/posts",response_model=list[PostResponse])
def get_posts(db: Annotated[Session, Depends(get_db)]):
    res = db.execute(select(Post))
    posts = res.scalars().all()
    
    return posts

@app.get("/api/posts/{post_id}",response_model=PostResponse)
def get_post(post_id: int, db: Annotated[Session, Depends(get_db)]):
    res = db.execute(select(Post).where(Post.id == post_id))
    post = res.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post_id {post_id} not found")
    
    return post

@app.delete("/api/posts/{post_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: Annotated[Session, Depends(get_db)]):
    res = db.execute(select(Post).where(Post.id == post_id))
    post = res.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post_id {post_id} not found")
    
    db.delete(post)
    db.commit()
    return post


def generic_http_exception_handler(request: Request, exception: Exception):
    if not isinstance(exception, StarletteHTTPException):
        raise exception

    message = exception.detail if exception.detail else "An error occurred"

    return JSONResponse(
        status_code=exception.status_code,
        content={"message": message}
    )


app.add_exception_handler(
    StarletteHTTPException,
    generic_http_exception_handler
)
