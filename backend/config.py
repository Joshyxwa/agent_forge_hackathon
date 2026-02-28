import os


WAVESPEED_API_KEY = os.environ.get("WAVESPEED_API_KEY", "")
INSFORGE_BASE_URL = os.environ.get("INSFORGE_BASE_URL", "")
INSFORGE_API_KEY = os.environ.get("INSFORGE_API_KEY", "")
INSFORGE_BUCKET_NAME = os.environ.get("INSFORGE_BUCKET_NAME", "agent_forge")
TINYFISH_API_KEY = os.environ.get("TINYFISH_API_KEY", "")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:3000")
PORT = int(os.environ.get("PORT", "8000"))
