import os
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


if os.environ.get("VERCEL"):
    DATABASE_URI = "sqlite:////tmp/tdl.db"
else:
    os.makedirs("instance", exist_ok=True)
    DATABASE_URI = "sqlite:///instance/tdl.db"

engine = create_engine(DATABASE_URI, connect_args={"check_same_thread": False}, echo=True)
Base = declarative_base()
db = SQLAlchemy()
