from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
from app.routers import account, token, raw_data


Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(account.router)
app.include_router(token.router)
app.include_router(raw_data.router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Accounts API"}
