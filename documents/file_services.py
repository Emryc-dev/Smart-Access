import mimetypes
from pathlib import Path


TEXT_EXTENSIONS = {".txt", ".csv", ".json", ".md", ".xml", ".html", ".css", ".js", ".py", ".log"}
OFFICE_EXTENSIONS = {".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".odt", ".ods", ".odp"}
IMAGE_PREFIX = "image/"
VIDEO_PREFIX = "video/"
AUDIO_PREFIX = "audio/"


def document_filename(document):
    return Path(document.file.name).name


def document_extension(document):
    return Path(document.file.name).suffix.lower()


def document_mimetype(document):
    mimetype, _ = mimetypes.guess_type(document.file.name)
    return mimetype or "application/octet-stream"


def document_kind(document):
    extension = document_extension(document)
    mimetype = document_mimetype(document)
    if mimetype == "application/pdf":
        return "pdf"
    if mimetype.startswith(IMAGE_PREFIX):
        return "image"
    if mimetype.startswith(VIDEO_PREFIX):
        return "video"
    if mimetype.startswith(AUDIO_PREFIX):
        return "audio"
    if extension in TEXT_EXTENSIONS or mimetype.startswith("text/"):
        return "text"
    if extension in OFFICE_EXTENSIONS:
        return "office"
    return "download"


def read_text_document(document):
    with document.file.open("rb") as file_object:
        raw = file_object.read()
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return raw.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace"), "utf-8"
