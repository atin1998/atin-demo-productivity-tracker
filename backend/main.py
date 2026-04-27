from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from pymongo import MongoClient
from passlib.context import CryptContext
from fastapi.middleware.cors import CORSMiddleware
import hashlib

# 🚀 Create app
app = FastAPI()

# 🔓 CORS (allow frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 📦 MongoDB connection
client = MongoClient("mongodb://localhost:27017")
db = client["productivity_tracker"]
users_collection = db["users"]

# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

import hashlib

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")



def verify_password(user_password: str,db_password:str):
    if user_password==db_password:
        return True

# 📥 Models
class SignupModel(BaseModel):
    name: str
    email: EmailStr
    password: str

class LoginModel(BaseModel):
    email: EmailStr
    password: str


@app.get("/")
def home():
    return {"message": "Backend is running 🚀"}

# users_collection.delete_many({})
@app.post("/signup")
def signup(user: SignupModel):

    if users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already exists")


    users_collection.insert_one({
        "name": user.name,
        "email": user.email,
        "password": user.password
    })

    return {"message": "Signup successful"}


@app.post("/login")
def login(user: LoginModel):

    db_user = users_collection.find_one({"email": user.email})

    if not db_user:
        raise HTTPException(status_code=400, detail="User not found")

    if not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=400, detail="Invalid password")

    return {
        "message": "Login successful",
        "user": {
            "name": db_user["name"],
            "email": db_user["email"]
        }
    }
from fastapi.responses import FileResponse

app = FastAPI()

@app.get("/login")
def get_login_page():
    return FileResponse("frontend/login.html")