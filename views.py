import html
from datetime import datetime

def human_size(n: int) -> str:
    units = ["B","KB","MB","GB","TB"]
    x = float(n)
    for u in units:
        if x < 1024 or u == "TB":
            return f"{x:.1f} {u}" if u != "B" else f"{int(x)} {u}"
        x /= 1024
    return f"{n} B"

def render_index(files, message: str = "") -> str:
    rows = []
    for it in files:
        # it es dict: it["name"], it["size"], it["mtime"]
        name = it["name"]
        t = datetime.fromtimestamp(it["mtime"]).strftime("%Y-%m-%d %H:%M")
        rows.append(f"""
          <tr>
            <td class="name"><a href="/files/{html.escape(name)}">{html.escape(name)}</a></td>
            <td>{human_size(it["size"])}</td>
            <td>{t}</td>
          </tr>
        """)

    msg_html = f'<div class="msg">{html.escape(message)}</div>' if message else ""

    return f"""
<!doctype html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>Simple HTTP File Transfer</title>
  <style>
    body {{ font-family: system-ui, Arial; padding: 24px; max-width: 900px; margin: auto; }}
    h1 {{ margin: 0 0 8px; }}
    .sub {{ color: #666; margin-bottom: 16px; }}
    .card {{ border: 1px solid #ddd; border-radius: 14px; padding: 16px; margin: 14px 0; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ padding: 10px; border-bottom: 1px solid #eee; text-align: left; }}
    th {{ color: #555; font-weight: 600; }}
    .name a {{ text-decoration: none; }}
    .name a:hover {{ text-decoration: underline; }}
    .msg {{ padding: 10px 12px; border-radius: 10px; background: #f6f6f6; margin-bottom: 12px; }}
    .row {{ display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }}
    input[type=file] {{ padding: 6px; }}
    button {{ padding: 8px 12px; border-radius: 10px; border: 1px solid #ddd; cursor: pointer; }}
    button:hover {{ filter: brightness(0.98); }}
    code {{ background: #f3f3f3; padding: 2px 6px; border-radius: 8px; }}
  </style>
</head>
<body>
  <h1>Simple HTTP File Transfer</h1>
  <div class="sub">GET for download · POST for upload · Streaming responses</div>

  <div class="card">
    {msg_html}
    <div class="row">
      <form action="/upload" method="post" enctype="multipart/form-data">
        <input type="file" name="file" required />
        <button type="submit">Upload</button>
      </form>
      <div>Health: <a href="/health">/health</a></div>
    </div>
  </div>

  <div class="card">
    <table>
      <tr><th>File</th><th>Size</th><th>Modified</th></tr>
      {''.join(rows) if rows else '<tr><td colspan="3"><i>No files yet</i></td></tr>'}
    </table>
  </div>

  <p class="sub">Click a filename to download it. Files are served from <code>shared/</code>.</p>
</body>
</html>
"""
