import os
import uuid

def ensure_shared(shared_dir: str) -> None:
    os.makedirs(shared_dir, exist_ok=True)

def list_files(shared_dir: str):
    ensure_shared(shared_dir)
    items = []
    for name in sorted(os.listdir(shared_dir)):
        full = os.path.join(shared_dir, name)
        if os.path.isfile(full):
            st = os.stat(full)
            items.append({
                "name": name,
                "size": st.st_size,
                "mtime": int(st.st_mtime),
            })
    return items

def save_upload(shared_dir: str, target_name: str, content: bytes) -> str:
    ensure_shared(shared_dir)

    target_name = os.path.basename(target_name.strip()) or f"upload_{uuid.uuid4().hex}"
    out = os.path.join(shared_dir, target_name)

    if os.path.exists(out):
        base, ext = os.path.splitext(target_name)
        target_name = f"{base}_{uuid.uuid4().hex[:6]}{ext}"
        out = os.path.join(shared_dir, target_name)

    with open(out, "wb") as f:
        f.write(content)

    return target_name
