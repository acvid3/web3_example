from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime

class UserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    password: str = Field(..., min_length=6, description="Password")
    email: Optional[str] = Field(None, description="Email address (optional)")

    @field_validator('username')
    @classmethod
    def validate_username(cls, value):
        if not value.isalnum() and '_' not in value:
            raise ValueError('Username must contain only letters, numbers, and underscores')
        return value

    class Config:
        json_schema_extra = {
            "example": {
                "username": "user123",
                "password": "securepassword123",
                "email": "user@example.com"
            }
        }

class UserLoginRequest(BaseModel):
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")

    class Config:
        json_schema_extra = {
            "example": {
                "username": "user123",
                "password": "securepassword123"
            }
        }

class UserResponse(BaseModel):
    id: str = Field(..., description="User ID")
    username: str = Field(..., description="Username")
    email: Optional[str] = Field(None, description="Email address")
    created_at: datetime = Field(..., description="Account creation date")
    wallet_count: int = Field(default=0, description="Number of wallets")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "username": "user123",
                "email": "user@example.com",
                "created_at": "2025-12-06T10:00:00",
                "wallet_count": 2
            }
        }

class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    user: UserResponse = Field(..., description="User information")

    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "user": {
                    "id": "507f1f77bcf86cd799439011",
                    "username": "user123",
                    "email": "user@example.com",
                    "created_at": "2025-12-06T10:00:00",
                    "wallet_count": 0
                }
            }
        }
