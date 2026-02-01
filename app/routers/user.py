from fastapi import HTTPException, status, Depends, APIRouter
from .. import schemas, utils
from sqlalchemy import select
from ..models import User as UserModel
from ..database import AsyncSession, get_db

router = APIRouter(
    prefix='/users',
    tags=['Users']
)

@router.post('/', status_code=status.HTTP_201_CREATED, response_model=schemas.UserOut)
async def create_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):

    # hash the password - user.password
    hashed_password = await utils.hash(user.password)
    user.password = hashed_password

    new_user = UserModel(**user.model_dump())

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user

@router.get('/{id}', status_code=status.HTTP_200_OK, response_model=schemas.UserOut)
async def get_user(id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(UserModel).where(UserModel.id == id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(detail=f'User with {id} does not exist', status_code=status.HTTP_404_NOT_FOUND)
    return user