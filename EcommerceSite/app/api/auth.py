from fastapi import APIRouter, Depends, HTTPException, status, Request, Response, Form
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordBearer
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.auth_service import AuthService
from app.schemas import UserCreate, UserLogin, Token, UserResponse, UserRegister
from app.services.user_service import UserService
from app.auth import optional_user_from_cookie
from pathlib import Path

router = APIRouter()
TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/api/login")


@router.get("/register")
async def register_page(request: Request):
    """User registration page."""
    user = optional_user_from_cookie(request)
    if user.get("user_id"):  # User already logged in
        return RedirectResponse(url="/", status_code=302)
    
    return templates.TemplateResponse("auth/register.html", {
        "request": request,
        "page_title": "Register",
        "user": user
    })


@router.get("/login")
async def login_page(request: Request):
    """User login page."""
    user = optional_user_from_cookie(request)
    print("User from cookie:", user)  # Debugging statement
    print("User ID:", user.get("user_id"))  # Debugging statement
    if user.get("user_id"):  # User already logged in
        return RedirectResponse(url="/", status_code=302)
    
    return templates.TemplateResponse("auth/login.html", {
        "request": request,
        "page_title": "Login",
        "user": user
    })


@router.post("/register", response_model=UserResponse)
async def register_user(
    request: Request,
    response: Response,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """Register a new user."""
    # Validate password confirmation
    if password != confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )
    
    auth_service = AuthService(db)
    
    # Check if user already exists
    existing_user = await auth_service.get_user_by_email(email)
    if existing_user:
        print("Existing user found with email:", email)  # Debugging statement  
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    user_data = UserCreate(name=name, email=email, password=password)
    user = await auth_service.create_user(user_data)
    print("New user created with ID:", user.id)  # Debugging statement
    await db.commit()
    
    # Create access token and set cookie
    access_token = auth_service.create_access_token(
        data={"sub": str(user.id), "email": user.email, "role": user.role}
    )
    
    # Set cookie for browser-based auth
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        secure=False,  # Set to True in production with HTTPS
        samesite="lax",
        max_age=1800  # 30 minutes
    )
    
    return user


@router.post("/api/register", response_model=UserResponse)
async def register_user_api(user_data: UserRegister, db: AsyncSession = Depends(get_db)):
    """Register a new user via JSON API."""
    if not user_data.passwords_match():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )
    
    auth_service = AuthService(db)
    
    # Check if user already exists
    existing_user = await auth_service.get_user_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    user = await auth_service.create_user(user_data)
    await db.commit()
    return user


@router.post("/login")
async def login_user(
    request: Request,
    response: Response,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """Login user and redirect to home page."""
    auth_service = AuthService(db)
    
    # Authenticate user
    user = await auth_service.authenticate_user(email, password)
    if not user:
        # Return to login page with error
        return templates.TemplateResponse("auth/login.html", {
            "request": request,
            "page_title": "Login",
            "error": "Incorrect email or password",
            "user": {}
        })
    
    # Create access token
    access_token = auth_service.create_access_token(
        data={"sub": str(user.id), "email": user.email, "role": user.role}
    )
    
    # Set cookie for browser-based auth
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        secure=False,  # Set to True in production with HTTPS
        samesite="lax",
        max_age=1800  # 30 minutes
    )
    
    # Redirect to home page
    return RedirectResponse(url="/", status_code=302)


@router.post("/api/login", response_model=Token)
async def login_user_api(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    """Login user and return access token via JSON API."""
    auth_service = AuthService(db)
    
    # Authenticate user
    user = await auth_service.authenticate_user(user_data.email, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token = auth_service.create_access_token(
        data={"sub": str(user.id), "email": user.email, "role": user.role}
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/logout")
async def logout_user(response: Response):
    """Logout user and clear auth cookie."""
    response.delete_cookie("access_token")
    return RedirectResponse(url="/", status_code=302)


@router.post("/api/logout")
async def logout_user_api():
    """Logout user via JSON API (client should handle token removal)."""
    return {"message": "Successfully logged out"}


# Dependency to get current user
async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    """Get current user from token."""
    auth_service = AuthService(db)
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = auth_service.verify_token(token)
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except Exception:
        raise credentials_exception
    
    user = await auth_service.get_user_by_email(email)
    if user is None:
        raise credentials_exception
    
    return UserResponse.model_validate(user)


# Dependency to get current admin user
async def get_current_admin_user(current_user: UserResponse = Depends(get_current_user)):
    """Get current admin user."""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user