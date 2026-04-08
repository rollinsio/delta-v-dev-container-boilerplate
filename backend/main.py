# =============================================================================
# FastAPI Application Entry Point
# =============================================================================
# This is where the FastAPI app is created and configured. FastAPI is a modern
# Python web framework for building APIs. It's fast, has automatic request
# validation, and generates interactive API docs at /docs.
#
# Uvicorn (the server in the Dockerfile CMD) looks for "main:app" — that means
# "the variable called 'app' in the file called 'main.py'".
# =============================================================================

from fastapi import FastAPI

from auth import router as auth_router

# Create the FastAPI application instance.
app = FastAPI()

# Include the auth router, which adds the /register, /login, and /me endpoints.
# Routers are a way to organize endpoints into separate files instead of
# putting everything in main.py.
app.include_router(auth_router)


@app.get("/health")
def health():
    """
    Health check endpoint. Returns {"status": "ok"} if the server is running.
    Useful for monitoring tools and Docker health checks to verify the
    service is alive.
    """
    return {"status": "ok"}
