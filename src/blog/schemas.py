from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserBase(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    email: EmailStr = Field(max_length=200)

class UserCreate(UserBase):
    pass

class UserUpdate(UserBase):
    username: str | None = Field(default=None, min_length=1, max_length=50)
    email: EmailStr | None = Field(default=None, max_length=200)
    image_file: str | None = Field(default=None, min_length=1, max_length=200)

class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True) # from_attributes=True allows Pydantic to read data from ORM models
    id: int
    image_file: str | None = None
    image_path: str

class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=50)
    desc: str = Field(min_length=1, max_length=200)


class PostCreate(PostBase):
    user_id: int # temp

class PostUpdate(PostBase):
    title: str | None = Field(default=None, min_length=1, max_length=50)
    desc: str | None = Field(default=None, min_length=1, max_length=200)

class PostResponse(PostBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    author: UserResponse
    date_posted: datetime