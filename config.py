import os

BASE_DIR = os.path.dirname(__file__)
SHARED_DIR = os.path.join(BASE_DIR, "shared")

HOST = "0.0.0.0"
PORT = 8000

MAX_UPLOAD_BYTES = 25 * 1024 * 1024
CHUNK_SIZE = 64 * 1024
