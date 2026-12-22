"""Pydantic models that validate requests and shape responses."""
from pydantic import BaseModel, ConfigDict, Field


class Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class UserIn(Input):
    username: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_]+$")
    password: str = Field(min_length=8, max_length=64)


class TaskIn(Input):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    done: bool = False


class TaskOut(BaseModel):
    id: int
    title: str
    description: str
    done: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
