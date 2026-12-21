import sys
from getpass import getpass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core import hasher
from app.db import models
from app.db.database import Base, SessionLocal, engine

Base.metadata.create_all(bind=engine)
email = input("Staff email: ").strip().lower()
password = getpass("Password (8+ characters): ")
if len(password) < 8:
    sys.exit("Password too short.")
with SessionLocal() as db:
    db.add(models.User(email=email, password_hash=hasher.hash(password), role="mess_staff"))
    db.commit()
print("Staff account created.")
