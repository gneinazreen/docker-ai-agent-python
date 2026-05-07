import os
import sqlmodel
from sqlmodel import SQLModel
from sqlmodel import Session

DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL == "":
    raise NotImplementedError("DATABASE_URL needs to be set.")

DATABASE_URL = DATABASE_URL.replace("postgres://", "postgres+psycopg://")

engine = sqlmodel.create_engine(DATABASE_URL)

def init_db():
    print("creating database tables...")
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
