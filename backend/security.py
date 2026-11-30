import os, hashlib, secrets, hmac
import jwt
from datetime import datetime, timedelta, timezone
from fastapi import Header, HTTPException

def hash_password(password):
    salt=secrets.token_hex(16)
    return salt+":"+hashlib.scrypt(password.encode(),salt=salt.encode(),n=16384,r=8,p=1).hex()

def verify(password,stored):
    salt,digest=stored.split(":")
    return hmac.compare_digest(digest,hashlib.scrypt(password.encode(),salt=salt.encode(),n=16384,r=8,p=1).hex())

def secret():
    value=os.environ.get("JWT_SECRET","")
    if len(value)<32: raise RuntimeError("JWT_SECRET too short")
    return value

def token(uid):
    return jwt.encode({"sub":str(uid),"iss":"documind","exp":datetime.now(timezone.utc)+timedelta(hours=1)},secret(),algorithm="HS256")

def identity(authorization: str=Header(default="")):
    try:
        if not authorization.startswith("Bearer "): raise ValueError()
        return int(jwt.decode(authorization[7:],secret(),algorithms=["HS256"],issuer="documind")["sub"])
    except (ValueError,KeyError,jwt.InvalidTokenError):
        raise HTTPException(401,"Authentication required")
