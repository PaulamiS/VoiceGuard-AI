
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from voiceguard.api.routes import router
from voiceguard.database import Base, engine
from voiceguard.config import ALLOWED_ORIGINS, MAX_REQUEST_SIZE
from voiceguard import db_models
from voiceguard.safety.routes import router as safety_router
from voiceguard.safety.invariant_routes import (
    router as invariant_router,
)
from voiceguard.safety.conversation_invariant_routes import (
    router as conversation_invariant_router,
)
from voiceguard.safety.audit_routes import (
    router as audit_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="VoiceGuard AI",
    description="AI Voice Agent Safety and Invariant Verification System",
    version="0.1.0",
    lifespan=lifespan
)


# Allow requests from our configured frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


# Basic request-size protection
@app.middleware("http")
async def request_size_limit(request: Request, call_next):
    content_length = request.headers.get("content-length")

    if content_length:
        try:
            request_size = int(content_length)
        except ValueError:
            return JSONResponse(
                status_code=400,
                content={"detail": "Invalid Content-Length header"}
            )

        if request_size > MAX_REQUEST_SIZE:
            return JSONResponse(
                status_code=413,
                content={"detail": "Request body too large"}
            )

    response = await call_next(request)

    # Basic security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"

    return response


app.include_router(router)
app.include_router(safety_router)
app.include_router(invariant_router)
app.include_router(conversation_invariant_router)
app.include_router(audit_router)
