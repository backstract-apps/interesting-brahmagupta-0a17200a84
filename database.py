

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-9cdb7d8575c84527ab17cb02cf535750-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzc1MzM4NTcsInAiOnsicm9hIjp7Im5zIjpbIjAxOWRkZDQ2LTI3MDEtNzc1NC1iOThmLWMyMjAxOTRkNTEwNSJdfSwicnciOnsibnMiOlsiMDE5ZGRkNDYtMjcwMS03NzU0LWI5OGYtYzIyMDE5NGQ1MTA1Il19fSwicmlkIjoiODI4YWQ5MTAtYWJiYi00MWZkLWE3MWItNWU1OWVhMjUzZjU2In0.TIJXY--pr82-r0TD-AsMpckX_9FoE5pi16HpgiV3fkMztzde_x3nPyB9b950s1sIh7znnMX5vqt5KzwLkdmOCg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

