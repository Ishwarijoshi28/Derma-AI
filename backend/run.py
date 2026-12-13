import uvicorn
import os
import sys

# Ensure backend directory is in python sys.path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    print(f"Starting Dr.Derma FastAPI backend on http://localhost:{port}")
    print(f"Interactive Swagger Documentation available at http://localhost:{port}/docs")
    uvicorn.run("app.main:app", host="127.0.0.1", port=port, reload=False)
