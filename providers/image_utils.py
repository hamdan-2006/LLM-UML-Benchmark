import base64, mimetypes
from pathlib import Path

def image_mime_type(path: Path) -> str:
    mime,_=mimetypes.guess_type(path.name)
    if mime not in {"image/png","image/jpeg","image/webp"}: raise ValueError(f"Unsupported image type: {path}")
    return mime

def image_base64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")

def image_data_url(path: Path) -> str:
    return f"data:{image_mime_type(path)};base64,{image_base64(path)}"
