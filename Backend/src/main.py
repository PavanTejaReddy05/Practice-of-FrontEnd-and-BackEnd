from fastapi import FastAPI;
from pydantic import BaseModel, Field
from pymongo import MongoClient
from dotenv import load_dotenv
import os
import requests
from pwdlib import PasswordHash

load_dotenv()
mongoUrl=os.getenv("MONGODB_URL")
client=MongoClient(mongoUrl)
db = client["Users"]          # Database Name
users_collection = db["users"]  # Collection Name
pwd_hash=PasswordHash.recommended()

app=FastAPI()


class signIn(BaseModel):
    username:str = Field(...,min_length=3)
    password:str = Field(...,min_length=3)

class userSignUp(BaseModel):
    name:str
    age:int
    password:str
    confirmPassword:str

def hashed_pwd(password:str):
    return pwd_hash.hash(password)

def verify_pwd(password: str, hashed_password: str) ->bool:
    return pwd_hash.verify(password, hashed_password)

@app.post("/signUp")
def signUpUser(user:userSignUp):
    if(user.password==user.confirmPassword):
        password=hashed_pwd(user.password)
        try:
            users_collection.insert_one({
                "name":user.name,
                "age":user.age,
                "password":password
            })
            return {"message":f'Hi {user.name}, Successfully uploaded the Data'}
        except Exception as e:
            return{"error":str(e)}
    else:
        return{"message":"Password Mismatch"}


    
@app.post("/signIn")
def signInfunc(credentials:signIn):
    user=users_collection.find_one({"name":credentials.username})
    if not user:
        return "No user found"
    if verify_pwd(credentials.password, user["password"]):
        return "User Signed Successfully"
    return "Username or Password are Incorrect"

@app.get("/getWeatherDetails")
def wetherDetails(city:str):
    APIKey=os.getenv("WeatherAPIKey")
    url=f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={APIKey}&units=metric"
    res=requests.get(url).json()
    data={
        "Name":city,
        "Longitude":res["coord"]["lon"],
        "Latitude":res["coord"]["lat"],
        "Description":res["weather"][0]["description"],
        "Temperature in Celcius":res["main"]["temp"]
        }
    # data=res
    return data
