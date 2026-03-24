#!/usr/bin/env python
"""Run the application."""
import uvicorn
from netback.app import app

if __name__ == "__main__":
    uvicorn.run(
        "netback.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )