from fastapi import HTTPException, status, Depends, APIRouter
from .. import schemas, oauth2
from sqlalchemy import select, update, func
from ..models import Post as PostModel, Vote as VoteModel, User as UserModel
from ..database import AsyncSession, get_db
from typing import List, Optional

from ..schemas import PostResponse

router = APIRouter(
    prefix='/posts',
    tags=['Posts']
)

@router.get("/", status_code=status.HTTP_200_OK, response_model=List[schemas.PostsWithVotesResponse])
async def get_posts(db: AsyncSession = Depends(get_db), current_user: int = Depends(oauth2.get_current_user),
                    limit: int = 10, skip: int = 0, search: Optional[str] = ""):
    #conn = await asyncpg.connect('postgresql://postgres:8565@localhost/fastapi_template')
    #my_posts = await conn.fetch('''SELECT * FROM posts''')
    #await conn.close()
    stmt = select(PostModel).where(PostModel.owner_id == current_user.id).limit(limit).offset(skip).filter(PostModel.title.contains(search))
    result = await db.execute(stmt)
    posts = result.scalars().all()

    stmt = (select(PostModel, func.count(VoteModel.post_id).label("votes")).join(VoteModel,
                                                                                VoteModel.post_id == PostModel.id, isouter=True)
            .group_by(PostModel.id).filter(PostModel.title.contains(search)).limit(limit).offset(skip))
    result = await db.execute(stmt)
    posts_votes = result.all()
    posts = [
        {
            "Post": {key: value for key, value in post_vote[0].__dict__.items() if not key.startswith('_')},
            "votes": post_vote[1],
        }
        for post_vote in posts_votes
    ]
    for post in posts:
        owner_id = post['Post']['owner_id']
        stmt = select(UserModel).where(UserModel.id == owner_id)
        result = await db.execute(stmt)
        owner = result.scalar_one_or_none()
        post['Post']['owner'] = owner
    print(posts)
    return posts

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.PostResponse)
async def create_posts(post: schemas.PostCreate, db: AsyncSession = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    # conn = await asyncpg.connect('postgresql://postgres:8565@localhost/fastapi_template')
    # my_post = await conn.fetch("""INSERT INTO posts (title, content, published) VALUES ($1, $2, $3) RETURNING *;""",
    #                            post.title, post.content, post.published)
    # await conn.close()

    new_post = PostModel(owner_id = current_user.id, **post.model_dump())

    db.add(new_post)
    await db.commit()
    await db.refresh(new_post)

    return new_post

@router.get('/{id}', status_code=status.HTTP_200_OK, response_model=schemas.PostsWithVotesResponse)
async def get_post(id: int, db: AsyncSession = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    # conn = await asyncpg.connect('postgresql://postgres:8565@localhost/fastapi_template')
    # my_post = await conn.fetch("""SELECT * FROM posts WHERE id = $1""", id)
    # if len(my_post) == 0:
    #     raise HTTPException(detail='Post not found', status_code=status.HTTP_404_NOT_FOUND)
    # await conn.close()
    stmt = select(PostModel).where(PostModel.id == id)
    result = await db.execute(stmt)
    post = result.scalar_one_or_none()
    if post is None:
        raise HTTPException(detail='Post not found', status_code=status.HTTP_404_NOT_FOUND)

    if post.owner_id != current_user.id:
        raise HTTPException(detail='Not authorized to perform request action', status_code=status.HTTP_403_FORBIDDEN)

    stmt = (select(PostModel, func.count(VoteModel.post_id).label("votes")).join(VoteModel,
                                                                                 VoteModel.post_id == PostModel.id,
                                                                                 isouter=True).group_by(PostModel.id)).where(PostModel.id == id)
    result = await db.execute(stmt)
    post = result.all()
    print(post)
    post = {'Post': {key: value for key, value in post[0][0].__dict__.items() if not key.startswith('_')},
            'votes': post[0][1]}
    stmt = select(UserModel).where(UserModel.id == post['Post']['owner_id'])
    result = await db.execute(stmt)
    owner = result.scalar_one_or_none()
    post['Post']['owner'] = owner
    return post

@router.delete('/{id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(id: int, db: AsyncSession = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    # conn = await asyncpg.connect('postgresql://postgres:8565@localhost/fastapi_template')
    #
    # my_post = await conn.fetch("""DELETE FROM posts WHERE id = $1 RETURNING *;""", id)
    # if len(my_post) == 0:
    #     raise HTTPException(detail='Post not found', status_code=status.HTTP_404_NOT_FOUND)
    post = select(PostModel).where(PostModel.id == id)
    result = await db.execute(post)
    deleted_post = result.scalar_one_or_none()

    if deleted_post is None:
        raise HTTPException(detail='Post not found', status_code=status.HTTP_404_NOT_FOUND)

    if deleted_post.owner_id != current_user.id:
        raise HTTPException(detail='Not authorized to perform request action', status_code=status.HTTP_403_FORBIDDEN)

    await db.delete(deleted_post)
    await db.commit()


@router.put('/{id}', status_code=status.HTTP_200_OK)
async def update_post(id: int, updated_post: schemas.PostCreate, db: AsyncSession = Depends(get_db),
                      response_model=schemas.PostResponse, current_user: int = Depends(oauth2.get_current_user)):
    # conn = await asyncpg.connect('postgresql://postgres:8565@localhost/fastapi_template')
    # my_post = await conn.fetch("""UPDATE posts SET title = $1, content = $2 WHERE id = $3 RETURNING *;""",
    #                            post.title, post.content, id)
    # if len(my_post) == 0:
    #     raise HTTPException(detail='Post not found', status_code=status.HTTP_404_NOT_FOUND)
    stmt = select(PostModel).where(PostModel.id == id)
    result = await db.execute(stmt)
    post = result.scalar_one_or_none()

    if post is None:
        raise HTTPException(detail='Post not found', status_code=status.HTTP_404_NOT_FOUND)

    if post.owner_id != current_user.id:
        raise HTTPException(detail='Not authorized to perform request action', status_code=status.HTTP_403_FORBIDDEN)


    update_stmt = update(PostModel).where(PostModel.id == id).values(**updated_post.model_dump())
    await db.execute(update_stmt)
    await db.commit()
    await db.refresh(post)

    return post