"""ASGI entrypoint for Vercel's Python runtime and local Uvicorn."""

from pathlib import Path

import streamlit as st
from starlette.responses import JSONResponse
from starlette.routing import Route


async def health(_request):
    return JSONResponse({"status": "ok", "service": "yearlens-ai"})


app = st.App(Path(__file__).with_name("app.py"), routes=[Route("/api/health", health)])
