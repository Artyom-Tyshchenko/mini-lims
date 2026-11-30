"""Entry point of the application."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import Base, engine
from .routers import analyses, samples


@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup: create tables if they do not exist yet.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Mini-LIMS",
    description="A small laboratory sample tracking API: samples, analyses and results.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(samples.router)
app.include_router(analyses.router)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}
