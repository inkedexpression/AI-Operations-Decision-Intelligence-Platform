from fastapi import APIRouter , HTTPException , Depends , status
from fastapi.security import OAuth2PasswordBearer , OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import UserDB
from app.schemas import Token , UserCreate ,UserResponse
from app.security import create_access_token , decode_Access_token , hash_password , verify_password


router = APIRouter(prefix="/auth",tags=["auth"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token:str = Depends(oauth2_scheme),db:Session=Depends(get_db)) -> UserDB:
    """Turn the token in the request into a real user, or reject with 401."""
    credentials_error = HTTPException(
        status_code= status.HTTP_401_UNAUTHORIZED,
        detail="could't validate credentials",
        headers={'WWW-Authenticate':"Bearer"},
    )

    user_id = decode_Access_token(token)
    if user_id is None:
        raise credentials_error
    user = db.get(UserDB,user_id)
    if user is None:
        raise credentials_error
    return user

@router.post("/register",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def register(body:UserCreate,db :Session = Depends(get_db)):
    email = body.email.lower()
    existing = db.scalars(select(UserDB).where(UserDB.email == email)).first()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,detail="Email alreay exists"
        )
    user = UserDB(email=email,hashed_password=hash_password(body.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login",response_model=Token)
def login(form:OAuth2PasswordRequestForm = Depends(),db:Session=Depends(get_db)):
    email = form.username.lower()
    user = db.scalars(select(UserDB).where(UserDB.email == email)).first()
    if user is None or not verify_password(form.password,user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email and password",
            headers={'WWW-Authenticate':"Bearer"},
        )

    return Token(access_token=create_access_token(user.id),token_type="bearer")

@router.get("/me",response_model=UserResponse)
def read_me(current_user:UserDB = Depends(get_current_user)):
    return current_user