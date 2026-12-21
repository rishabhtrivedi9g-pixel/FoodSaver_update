from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
#load the database URL from the environment variable
import os
from dotenv import load_dotenv
load_dotenv()
database_url=os.getenv("DATABASE_URL")
if not database_url:
    raise ValueError("DATABASE_URL environment variable is not set.")
if database_url.startswith("mysql://"):
    database_url = database_url.replace("mysql://", "mysql+pymysql://", 1)
if database_url.startswith("sqlite"):
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
else:
    engine = create_engine(database_url, pool_pre_ping=True, pool_recycle=1800,
                           isolation_level="READ COMMITTED")
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()

#Dependencies for FASTAPI database session
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

# print(f"Connecting to database at {database_url}")