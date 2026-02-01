from fastapi import APIRouter, Depends, status, HTTPException, Response
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from sqlalchemy import select
from .. import database, schemas, models, utils, oauth2

router = APIRouter(tags=['Authentication'])

@router.post('/login', response_model = schemas.Token)
async def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: database.AsyncSession = Depends(database.get_db)):

    # username =
    # password =

    stmt = select(models.User).where(models.User.email == user_credentials.username)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(detail='Invalid Credentials', status_code=status.HTTP_403_FORBIDDEN)

    if not await utils.verify(user_credentials.password, user.password):
        raise HTTPException(detail='Invalid Credentials', status_code=status.HTTP_403_FORBIDDEN)

    # create a token
    # return token

    access_token = await oauth2.create_access_token(data={"user_id": user.id})

    return {"access_token": access_token, "token_type": "Bearer"}