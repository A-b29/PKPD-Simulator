"""
PKPD Simulator Backend - FastAPI Application
This file imports the main app from the refactored package structure.
All business logic has been moved to: backend/app/
"""

from app.main import app

__all__ = ["app"]


if __name__ == '__main__':
    import uvicorn
    import os
    
    # Get host and port from environment variables or use defaults
    host = os.environ.get('SERVER_HOST', '127.0.0.1')
    port = int(os.environ.get('SERVER_PORT', 8000))
    
    uvicorn.run('app.main:app', host=host, port=port, reload=True)
