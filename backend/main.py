from fastapi import FastAPI
from app.database import Base, engine
from app.routers import account, token


Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(account.router)
app.include_router(token.router)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Accounts API"}
