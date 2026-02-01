from fastapi import HTTPException, status, Depends, APIRouter
from .. import schemas, utils, oauth2
from sqlalchemy import select
from ..models import Vote, Post
from ..database import AsyncSession, get_db

router = APIRouter(
    prefix='/vote',
    tags=['Votes']
)

@router.post("/", status_code=status.HTTP_201_CREATED)
async def vote(vote: schemas.Vote,
               db: AsyncSession = Depends(get_db),
               current_user: int = Depends(oauth2.get_current_user)):
    stmt = select(Post).where(Post.id == vote.post_id)
    result = await db.execute(stmt)
    post_founded = result.scalar_one_or_none()
    if not post_founded:
        raise HTTPException(detail="Post not found", status_code=status.HTTP_404_NOT_FOUND)
    stmt = select(Vote).where(Vote.post_id == vote.post_id, Vote.user_id == current_user.id)
    result = await db.execute(stmt)
    vote_founded = result.scalar_one_or_none()

    if vote.dir == 1:
        if vote_founded:
            raise HTTPException(detail=f"Post already voted by user {current_user.id}", status_code=status.HTTP_409_CONFLICT)
        new_vote = Vote(post_id = vote.post_id, user_id = current_user.id)
        db.add(new_vote)
        await db.commit()
        await db.refresh(new_vote)
        return {"message": "successfully added vote"}
    else:
        if not vote_founded:
            raise HTTPException(detail="Vote not found", status_code=status.HTTP_404_NOT_FOUND)

        await db.delete(vote_founded)
        await db.commit()
        return {"message": "successfully deleted vote"}