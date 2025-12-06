from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from typing import Dict, Any

from app.models.user_schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse
)
from app.services.auth_service import AuthService
from app.adapters.user_mongodb_adapter import UserMongoDBAdapter

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def get_auth_service() -> AuthService:
    return AuthService()

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    request: UserRegisterRequest,
    auth_service: AuthService = Depends(get_auth_service)
):

    try:
        user_data = auth_service.register_user(
            username=request.username,
            password=request.password,
            email=request.email
        )

        access_token = auth_service.create_access_token(
            user_id=user_data["id"],
            username=user_data["username"]
        )

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(**user_data)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@router.post("/login", response_model=TokenResponse)
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service: AuthService = Depends(get_auth_service)
):

    try:
        user_data = auth_service.authenticate_user(
            username=form_data.username,
            password=form_data.password
        )

        if not user_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token = auth_service.create_access_token(
            user_id=user_data["id"],
            username=user_data["username"]
        )

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(**user_data)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}"
        )

@router.post("/login-json", response_model=TokenResponse)
def login_user_json(
    request: UserLoginRequest,
    auth_service: AuthService = Depends(get_auth_service)
):

    try:
        user_data = auth_service.authenticate_user(
            username=request.username,
            password=request.password
        )

        if not user_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token = auth_service.create_access_token(
            user_id=user_data["id"],
            username=user_data["username"]
        )

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(**user_data)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}"
        )

@router.get("/me", response_model=UserResponse)
def get_current_user_info(
    token: str = Depends(oauth2_scheme),
    auth_service: AuthService = Depends(get_auth_service)
):

    try:
        user_data = auth_service.get_current_user(token)

        if not user_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return UserResponse(**user_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get user info: {str(e)}"
        )
