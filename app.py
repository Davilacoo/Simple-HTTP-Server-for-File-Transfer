import os
import re
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

import config
import storage_fs
import views
from security import safe_join  # si no usas paquete

def guess_mime(filename: str) -> str:
    ext = filename.lower().split(".")[-1] if "." in filename else ""
    return {
        "txt": "text/plain; charset=utf-8",
        "html": "text/html; charset=utf-8",
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "pdf": "application/pdf",
        "zip": "application/zip",
    }.get(ext, "application/octet-stream")

def parse_multipart(body: bytes, boundary: str):
    """
    Parsing MUY simple para multipart/form-data:
    - localiza la parte name="file"
    - extrae filename y contenido
    """
    boundary_bytes = ("--" + boundary).encode("utf-8")
    parts = body.split(boundary_bytes)

    for part in parts:
        part = part.strip()
        if not part or part == b"--":
            continue
        if b"\r\n\r\n" not in part:
            continue

        header_blob, content = part.split(b"\r\n\r\n", 1)
        headers = header_blob.decode("utf-8", errors="replace").split("\r\n")

        disp = next((h for h in headers if h.lower().startswith("content-disposition:")), "")
        if 'name="file"' not in disp:
            continue

        m = re.search(r'filename="([^"]+)"', disp)
        filename = m.group(1) if m else "upload.bin"

        if content.endswith(b"\r\n"):
            content = content[:-2]

        return filename, content

    return None, None

class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, status: int, content_type: str, data: bytes):
        # Teoría HTTP: status line + headers + body
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, location="/"):
        self.send_response(303)          # POST-redirect-GET (patrón web típico)
        self.send_header("Location", location)
        self.end_headers()

    def do_GET(self):
        storage_fs.ensure_shared(config.SHARED_DIR)
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/health":
            return self.send_bytes(200, "text/plain; charset=utf-8", b"OK")

        if path == "/" or path == "":
            files = storage_fs.list_files(config.SHARED_DIR)
            html_page = views.render_index(files)
            return self.send_bytes(200, "text/html; charset=utf-8", html_page.encode("utf-8"))

        if path.startswith("/files/"):
            user_part = path[len("/files/"):]
            try:
                full = safe_join(config.SHARED_DIR, user_part)  # teoría: anti traversal
            except ValueError:
                return self.send_bytes(400, "text/plain; charset=utf-8", b"Bad path")

            if not os.path.isfile(full):
                return self.send_bytes(404, "text/plain; charset=utf-8", b"File not found")

            filename = os.path.basename(full)
            size = os.path.getsize(full)
            mime = guess_mime(filename)

            # Teoría: Content-Disposition fuerza descarga
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(size))
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.end_headers()

            # Teoría redes: streaming evita cargar todo en RAM
            with open(full, "rb") as f:
                while True:
                    chunk = f.read(config.CHUNK_SIZE)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
            return

        return self.send_bytes(404, "text/plain; charset=utf-8", b"Not found")

    def do_POST(self):
        storage_fs.ensure_shared(config.SHARED_DIR)
        parsed = urlparse(self.path)
        path = parsed.path

        if path != "/upload":
            return self.send_bytes(404, "text/plain; charset=utf-8", b"Not found")

        length = self.headers.get("Content-Length")
        if not length:
            return self.send_bytes(411, "text/plain; charset=utf-8", b"Length Required")

        try:
            length = int(length)
        except ValueError:
            return self.send_bytes(400, "text/plain; charset=utf-8", b"Bad Content-Length")

        if length > config.MAX_UPLOAD_BYTES:
            return self.send_bytes(413, "text/plain; charset=utf-8", b"Payload too large")

        ctype = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in ctype:
            return self.send_bytes(400, "text/plain; charset=utf-8", b"Expected multipart/form-data")

        m = re.search(r"boundary=(.+)", ctype)
        if not m:
            return self.send_bytes(400, "text/plain; charset=utf-8", b"Missing boundary")
        boundary = m.group(1).strip().strip('"')

        body = self.rfile.read(length)
        filename, content = parse_multipart(body, boundary)
        if filename is None:
            return self.send_bytes(400, "text/plain; charset=utf-8", b"No file part")

        saved = storage_fs.save_upload(config.SHARED_DIR, filename, content)

        # Patrón web: tras POST, rediriges a GET /
        self.redirect("/")

def main():
    storage_fs.ensure_shared(config.SHARED_DIR)
    server = ThreadingHTTPServer((config.HOST, config.PORT), Handler)
    print(f"Serving on http://localhost:{config.PORT}")
    print(f"Shared folder: {config.SHARED_DIR}")
    server.serve_forever()

if __name__ == "__main__":
    main()
