from http.server import BaseHTTPRequestHandler
import sys, os, traceback

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        info = [f"Python: {sys.version}", f"CWD: {os.getcwd()}", f"Files: {os.listdir('.')}"]
        try:
            import fastapi
            info.append(f"FastAPI: {fastapi.__version__}")
        except Exception:
            info.append("FastAPI err: " + traceback.format_exc())
        try:
            ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if ROOT_DIR not in sys.path:
                sys.path.insert(0, ROOT_DIR)
            from app.database.db import init_db, seed_demo_data
            from app.main import app
            init_db()
            seed_demo_data()
            info.append("App import + DB init: OK")
        except Exception:
            info.append("App err: " + traceback.format_exc())
        self.wfile.write("\n".join(info).encode('utf-8'))
