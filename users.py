from database import db
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
import os
from dotenv import load_dotenv
import uvicorn
import bcrypt

load_dotenv()

app = FastAPI(title='Simple App', version="1.0.0")

class Item(BaseModel):
    name: str = Field(..., examples=['string'])
    email: str = Field(..., examples=['sam@email.com'])
    password: str = Field(..., examples=['sam123'])
    userType: str = Field(..., examples='student')
    
    
@app.post("/signup")
def signup(input: Item):
    try:
        duplicate_query = text("""
                SELECT * FROM users
                WHERE EMAIL = :email
                               """) 
        existing = db.execute(duplicate_query, {"email": input.email})
        if existing:
            print("Email already exist")
            # raise HTTPException(status_code=400, detail="Email aready exists")

        query = text("""
        INSERT INTO users (name, email, password, userType)
        VALUES(:name, :email, :password, :userType)
        """)
        
        salt = bcrypt.gensalt()
        hashedpassword = bcrypt.hashpw(input.password.encode('utf-8'), salt)
        print(hashedpassword)
        
        db.execute(query, {"name": input.name, "email": input.email, "password": hashedpassword, "userType": input.userType})
        db.commit()

        return {"message": "User created successfully", 
                "data": {"name": input.name, "email": input.email, 'userType': input.userType}
                }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail= e)


class LoginRequest(BaseModel):
    email: str = Field(..., example="sam@gmail.com")
    password: str = Field(..., examples="sam123")

@app.post("/login")
def login(input: LoginRequest):
    try:
        query = text("""
                SELECT * FROM users where email = :email
                    """)
        result = db.execute(query, {"email": input.email}).fetchone()

        if not result:
            raise HTTPException(status_code = 400, detail="Invalid email or password")

    except Exception as e:
        raise HTTPException(status_code=500, detail = str(e))
    
if __name__ == "__main__":
    uvicorn.run(app, host=os.getenv("host"), 
        port=int(os.getenv("port")))