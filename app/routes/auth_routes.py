from fastapi import APIRouter
from app.database import session
from app.models.user import User
from pydantic import BaseModel


router =APIRouter()

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/register")
def register_user(request: RegisterRequest):
    # Here you would typically add code to save the user to a database
    db = session()
    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        return {"success": False, "message": "User already exists"}
    new_user = User(name=request.name, email=request.email, password=request.password)
    db.add(new_user)
    db.commit()
    return {
        "success": True,
        "message": f"User {request.name} registered successfully!"}


@router.post("/login")
def login_user(request: LoginRequest):
    db = session()

    user = db.query(User).filter(User.email == request.email).first()

    if not user:
        return {"success": False, "message": "Email doesn't exist"}

    if user.password != request.password:
        return {"success": False, "message": "Incorrect password"}

    return {
        "success": True,
        "message": "Login successful",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }