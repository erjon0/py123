"""
Run script for Top Schools Dashboard
This script starts both the FastAPI backend and Streamlit frontend
"""
import subprocess
import sys
import os
import time
import threading

# Change to the top_schools directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Initialize database first
print("Initializing database...")
from database import create_database
create_database()
print("Database initialized successfully!")


def run_backend():
    """Run FastAPI backend server"""
    print("\nStarting FastAPI backend on http://localhost:8000...")
    subprocess.run([
        sys.executable, "-m", "uvicorn", 
        "api:app", 
        "--host", "0.0.0.0", 
        "--port", "8000",
        "--reload"
    ])


def run_frontend():
    """Run Streamlit frontend"""
    # Wait for backend to start
    time.sleep(2)
    print("\nStarting Streamlit frontend on http://localhost:8501...")
    subprocess.run([
        sys.executable, "-m", "streamlit", 
        "run", "app.py",
        "--server.port", "8501",
        "--server.address", "0.0.0.0"
    ])


if __name__ == "__main__":
    print("=" * 60)
    print("    TOP 100 WORLD UNIVERSITIES DASHBOARD")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "backend":
            run_backend()
        elif sys.argv[1] == "frontend":
            run_frontend()
        elif sys.argv[1] == "init":
            print("Database initialization complete!")
    else:
        # Run both in separate threads
        backend_thread = threading.Thread(target=run_backend, daemon=True)
        frontend_thread = threading.Thread(target=run_frontend, daemon=True)
        
        backend_thread.start()
        frontend_thread.start()
        
        print("\n" + "=" * 60)
        print("Services started!")
        print("  - Backend API: http://localhost:8000")
        print("  - API Docs:    http://localhost:8000/docs")
        print("  - Frontend:    http://localhost:8501")
        print("=" * 60)
        print("\nPress Ctrl+C to stop all services")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down...")
