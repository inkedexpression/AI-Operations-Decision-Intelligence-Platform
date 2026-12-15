import os
from datetime import timezone , timedelta , datetime

import jwt
from pwdlib import PasswordHash

SECRET_KEY = os.getenv("SECRET_KEY","dev-only-secret-change-me")
ALGORITHM = 'HS256'
ACCESS_TOKEN_MINUTES = 60

password_hash = PasswordHash.recommended()

def hash_password(password:str) -> str:
    """Turn a real password into a scrambled one that is safe to store."""
    return password_hash.hash(password)

def verify_password(plain_password:str,hashed_password:str)->bool:
    """Check a typed password against the stored scrambled one."""
    return password_hash.verify(plain_password,hashed_password)

def create_access_token(user_id:int)-> str:
     """Make a signed token that says 'this is user X' and expires in 60 minutes."""
     expires  = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_MINUTES)
     payload = {'sub':str(user_id),'exp':expires}
     return jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)

def decode_Access_token(token:str)->None:
    """Return the user id inside a valid token, or None if it is fake or expired."""
    try:
        payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        return int(payload['sub'])
    except (jwt.PyJWTError,KeyError,ValueError):
        return None



