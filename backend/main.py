import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import Base, engine
from app.routers import (
    account,
    token,
    raw_data,
    manage_users,
    receive_code_token,
    ip_config,
    country_code,
)


Base.metadata.create_all(bind=engine)

# 若不带root_path，且在nginx中去除前缀，会导致docs不可用，并且端点路径不严格，静态文件路径又要求严格
# 建议带上root_path，并不在nginx中去除前缀，这样普通端点，静态文件，docs都能正常工作
app = FastAPI(root_path="/api")

app.include_router(account.router)
app.include_router(token.router)
app.include_router(raw_data.router)
app.include_router(manage_users.router)
app.include_router(receive_code_token.router)
app.include_router(ip_config.router)
app.include_router(country_code.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://ash", "http://43.134.124.245", "null", "http://backend1.yunznkj.com"],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "This is Clouds"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
