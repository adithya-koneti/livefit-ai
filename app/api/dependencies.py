from fastapi import Depends
from sqlalchemy.orm import Session
from app.repositories.database import get_db


def db_session(db: Session = Depends(get_db)):
    return db
