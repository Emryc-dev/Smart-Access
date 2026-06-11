import base64
import hashlib
import json
import os
import tempfile
from io import BytesIO

import numpy as np
from django.conf import settings
from django.core.files.base import ContentFile

from employees.models import Employee


def _load_image_bytes(image_path_or_array):
    if isinstance(image_path_or_array, np.ndarray):
        return image_path_or_array.tobytes()
    if hasattr(image_path_or_array, "read"):
        pos = image_path_or_array.tell() if hasattr(image_path_or_array, "tell") else None
        if hasattr(image_path_or_array, "seek"):
            image_path_or_array.seek(0)
        content = image_path_or_array.read()
        if pos is not None:
            image_path_or_array.seek(pos)
        if not content:
            raise ValueError("Image data is empty. Please capture the face again or upload a valid photo.")
        return content
    with open(str(image_path_or_array), "rb") as image_file:
        content = image_file.read()
    if not content:
        raise ValueError("Image data is empty. Please capture the face again or upload a valid photo.")
    return content


def _mock_embedding(raw_bytes):
    digest = hashlib.sha256(raw_bytes).digest()
    values = [round(byte / 255, 6) for byte in digest]
    return {"engine": "mock", "vector": values}


def _opencv_validate_face(path):
    try:
        import cv2

        image = cv2.imread(path)
        if image is None:
            return False
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        classifier_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        cascade = cv2.CascadeClassifier(classifier_path)
        faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(60, 60))
        return len(faces) > 0
    except Exception:
        return True


def _opencv_embedding(raw_bytes):
    try:
        import cv2

        if not raw_bytes:
            raise ValueError("Image data is empty. Please capture the face again or upload a valid photo.")
        image_array = np.frombuffer(raw_bytes, dtype=np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError("Unable to read the submitted image.")
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        classifier_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        cascade = cv2.CascadeClassifier(classifier_path)
        faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(60, 60))
        if len(faces) == 0:
            raise ValueError("No face detected in the submitted image.")
        x, y, w, h = sorted(faces, key=lambda face: face[2] * face[3], reverse=True)[0]
        face = gray[y : y + h, x : x + w]
        face = cv2.resize(face, (64, 64))
        face = cv2.equalizeHist(face)
        vector = face.astype("float32").flatten()
        vector = (vector - vector.mean()) / (vector.std() + 1e-6)
        return {"engine": "opencv", "vector": vector.round(6).tolist()}
    except ImportError as exc:
        raise RuntimeError("OpenCV is not installed. Run pip install opencv-python or use FACE_RECOGNITION_MODE=mock.") from exc
    except Exception as exc:
        if exc.__class__.__name__ == "error":
            raise ValueError("Unable to read the submitted image. Please capture the face again.") from exc
        raise


def extract_face_embedding(image_path_or_array):
    raw_bytes = _load_image_bytes(image_path_or_array)

    if settings.FACE_RECOGNITION_MODE == "opencv":
        return _opencv_embedding(raw_bytes)

    if settings.FACE_RECOGNITION_MODE == "face_recognition":
        try:
            import face_recognition

            with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                tmp.write(raw_bytes)
                tmp_path = tmp.name
            try:
                image = face_recognition.load_image_file(tmp_path)
                face_locations = face_recognition.face_locations(image, model="hog")
                if not face_locations:
                    raise ValueError("No face detected in the submitted image.")
                if len(face_locations) > 1:
                    raise ValueError("Multiple faces detected. Please scan only one person at a time.")
                encodings = face_recognition.face_encodings(image, known_face_locations=face_locations)
                if not encodings:
                    raise ValueError("No face detected in the submitted image.")
                return {"engine": "face_recognition", "vector": encodings[0].tolist()}
            finally:
                os.unlink(tmp_path)
        except ImportError as exc:
            raise RuntimeError("face_recognition is not installed. Use FACE_RECOGNITION_MODE=mock or install face_recognition.") from exc

    if settings.FACE_RECOGNITION_MODE == "deepface":
        try:
            from deepface import DeepFace

            with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                tmp.write(raw_bytes)
                tmp_path = tmp.name
            try:
                if not _opencv_validate_face(tmp_path):
                    raise ValueError("No face detected in the submitted image.")
                representation = DeepFace.represent(img_path=tmp_path, model_name="Facenet", enforce_detection=True)
                return {"engine": "deepface", "vector": representation[0]["embedding"]}
            finally:
                os.unlink(tmp_path)
        except ImportError as exc:
            raise RuntimeError("DeepFace is not installed. Use FACE_RECOGNITION_MODE=mock or install DeepFace.") from exc

    return _mock_embedding(raw_bytes)


def compare_faces(captured_embedding, stored_embedding):
    if isinstance(stored_embedding, str):
        stored_embedding = json.loads(stored_embedding)
    if not captured_embedding or not stored_embedding:
        return False, 0

    captured = np.array(captured_embedding.get("vector", []), dtype=float)
    stored = np.array(stored_embedding.get("vector", []), dtype=float)
    if captured.size == 0 or stored.size == 0 or captured.shape != stored.shape:
        return False, 0

    if captured_embedding.get("engine") == "face_recognition" or stored_embedding.get("engine") == "face_recognition":
        distance = float(np.linalg.norm(captured - stored))
        score = max(0.0, 1.0 - distance)
        return distance <= settings.FACE_DISTANCE_THRESHOLD, score

    similarity = float(np.dot(captured, stored) / (np.linalg.norm(captured) * np.linalg.norm(stored)))
    return similarity >= settings.FACE_MATCH_THRESHOLD, similarity


def find_matching_employee(face_embedding, exclude_employee_id=None):
    best_employee = None
    best_score = 0
    second_score = 0

    employees = Employee.objects.filter(face_data__isnull=False).select_related("department")
    if exclude_employee_id:
        employees = employees.exclude(pk=exclude_employee_id)

    for employee in employees:
        matched, score = compare_faces(face_embedding, employee.face_data)
        if score > best_score:
            second_score = best_score
            best_score = score
            best_employee = employee
        elif score > second_score:
            second_score = score

    if not best_employee:
        return None, best_score

    matched, _ = compare_faces(face_embedding, best_employee.face_data)
    if not matched:
        return None, best_score

    if second_score and (best_score - second_score) < settings.FACE_MATCH_MARGIN:
        return None, best_score

    return best_employee, best_score


def recognize_employee(captured_image):
    captured_embedding = extract_face_embedding(captured_image)
    return find_matching_employee(captured_embedding)


def image_from_data_url(data_url):
    if "," in data_url:
        _, encoded = data_url.split(",", 1)
    else:
        encoded = data_url
    return ContentFile(base64.b64decode(encoded), name="face-capture.jpg")
