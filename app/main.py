from fastapi import FastAPI
from app.routes.auth import router as auth_router
from app.routes.expenses import router as expenses_router

app = FastAPI(title="Excelsior API", version="1.0.0")

app.include_router(auth_router)
app.include_router(expenses_router)

@app.get("/")
def root():
    return {"message": "Excelsior API running"}
