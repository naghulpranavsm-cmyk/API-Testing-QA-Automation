"""Request validation and safe response shapes."""

from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    field_validator,
)

MAX_ID = 2**31 - 1
Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Input):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)

    @field_validator("password")
    @classmethod
    def bcrypt_limit(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("Password must be at most 72 bytes")
        return value


class UserCreate(Login):
    name: Name
    password: str = Field(min_length=8, max_length=72)


class UserUpdate(Input):
    name: Name
    email: EmailStr


class ProductIn(Input):
    name: Name
    description: str = Field(default="", max_length=500)
    price: float = Field(gt=0, le=1_000_000, strict=True, allow_inf_nan=False)
    stock: int = Field(ge=0, le=1_000_000, strict=True)


class OrderCreate(Input):
    product_id: int = Field(ge=1, le=MAX_ID, strict=True)
    quantity: int = Field(ge=1, le=1000, strict=True)


class OrderUpdate(Input):
    status: Literal["shipped", "cancelled"]


class Output(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int


class UserOut(Output):
    name: str
    email: str
    role: str


class ProductOut(Output):
    name: str
    description: str
    price: float
    stock: int


class OrderOut(Output):
    user_id: int
    product_id: int
    quantity: int
    total: float
    status: str
