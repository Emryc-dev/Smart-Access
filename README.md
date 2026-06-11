# Smart Access

Smart Access is an enterprise document access management system built with Django. It combines facial authentication, department-based authorization, protected document delivery, exceptional access workflows, and audit logging in a modern security-oriented web interface.

The project is designed as a complete academic and professional MVP for managing internal company documents according to employee identity and department permissions.

## Overview

Smart Access provides two main workspaces:

- **Administrator console** for managing employees, departments, documents, facial enrollment, access requests, and audit logs.
- **Employee portal** where employees authenticate by facial recognition and access only the documents they are authorized to view.

The system enforces document access on the backend. Files are never considered authorized only because they appear in the frontend.

## Key Features

- Facial authentication for employees through webcam capture.
- Employee enrollment with uploaded photo or webcam capture.
- Department-based access control for internal documents.
- Exceptional access request workflow with approval and rejection.
- Secure document preview for PDF, images, audio, video, and text files.
- Direct text document editing with version history.
- Optional ONLYOFFICE integration for Word, Excel, and PowerPoint editing.
- Protected document download and preview routes.
- Access logs for authentication, document access, denied attempts, and request actions.
- Search and filtering across employees, documents, departments, requests, and logs.
- Responsive dark enterprise dashboard interface.
- PostgreSQL database support for development and deployment.

## Technology Stack

- **Backend:** Python, Django
- **Database:** PostgreSQL
- **Frontend:** HTML, CSS, JavaScript
- **Facial recognition:** `face_recognition`, OpenCV fallback, optional DeepFace mode
- **File storage:** Django `FileField`
- **Document editing:** Built-in text editor, optional ONLYOFFICE Docs integration
- **Authentication:** Django authentication for administrators, custom employee session for facial login

## Project Structure

```text
Smart Access
├── accounts/            # Admin authentication and dashboard
├── employees/           # Employee management and facial enrollment
├── departments/         # Department management
├── documents/           # Documents, previews, downloads, editing, versioning
├── access_requests/     # Exceptional access workflow
├── access_logs/         # Audit trail
├── face_auth/           # Facial recognition services and login flow
├── templates/           # Django templates
├── static/              # CSS and JavaScript assets
├── media/               # Uploaded files in development
└── faceaccess_enterprise/
```

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd <repository-folder>
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file from the example file:

```bash
copy .env.example .env
```

On Linux/macOS:

```bash
cp .env.example .env
```

Update the PostgreSQL credentials in `.env`:

```env
POSTGRES_DB=smart_access
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
```

### 5. Create the PostgreSQL database

```sql
CREATE DATABASE smart_access;
```

### 6. Apply migrations

```bash
python manage.py migrate
```

### 7. Create an administrator

```bash
python manage.py createsuperuser
```

Optional demo data:

```bash
python manage.py seed_demo
```

### 8. Run the development server

```bash
python manage.py runserver
```

Default local URL:

```text
http://127.0.0.1:8000/
```

## Facial Recognition Configuration

The facial recognition layer is implemented in `face_auth/services.py`. The active backend is controlled through:

```env
FACE_RECOGNITION_MODE=face_recognition
```

Supported modes:

- `face_recognition`: primary biometric backend using 128-dimensional facial embeddings.
- `opencv`: fallback mode based on OpenCV face detection and normalized face vectors.
- `deepface`: optional backend if DeepFace is installed.
- `mock`: development-only mode for UI testing without biometric dependencies.

Additional matching settings:

```env
FACE_MATCH_THRESHOLD=0.86
FACE_DISTANCE_THRESHOLD=0.45
FACE_MATCH_MARGIN=0.04
```

For production or defense demonstrations, `face_recognition` is recommended when available.

## Document Preview And Editing

Smart Access supports protected document opening through Django authorization routes.

Built-in preview support:

- PDF documents
- Images
- Audio files
- Video files
- Text-based files such as `.txt`, `.csv`, `.json`, `.md`, `.xml`, `.html`, `.css`, `.js`, `.py`

Text-based files can be edited directly from the browser. Each save creates a `DocumentVersion` record before replacing the active document file.

Office documents such as `.docx`, `.xlsx`, and `.pptx` can be edited through ONLYOFFICE Docs when a Document Server is configured:

```env
ONLYOFFICE_DOCUMENT_SERVER_URL=http://127.0.0.1:8080
```

ONLYOFFICE is optional. The application remains fully usable without it for preview, protected download, and text editing.

## Security Model

Smart Access applies access control at the backend level.

- Admin routes are protected by Django authentication.
- Employee routes are protected by a custom employee session created after facial login.
- Document access is checked before preview, download, and editing.
- Department documents are available only to employees in the matching department.
- Approved exceptional requests grant document-specific access.
- Denied document access attempts are logged.
- Office editor file delivery uses signed temporary URLs.
- CSRF protection is enabled for forms and facial scan requests.
- Facial embeddings are stored as structured JSON data.

## Audit Logging

The system records security-relevant events, including:

- Successful facial login
- Failed facial login
- Denied document access
- Document preview
- Document download
- Document editing
- Access request submission
- Access request approval or rejection

Audit logs are available from the administrator console.

## Testing Workflow

Recommended manual test sequence:

1. Create departments.
2. Register employees with facial data.
3. Upload documents and assign them to departments.
4. Authenticate as an employee through facial login.
5. Confirm that department documents are visible.
6. Attempt to access a document from another department.
7. Submit an exceptional access request.
8. Approve or reject the request from the admin console.
9. Re-test document access after approval.
10. Review access logs for all actions.

## Development Notes

- Uploaded files are stored in `media/` during development.
- Static assets are stored in `static/`.
- Environment-specific values should remain in `.env`.
- `.env`, uploaded media, virtual environments, and local database files should not be committed.

## Roadmap

Possible future improvements:

- JWT-secured ONLYOFFICE integration.
- Advanced image editing.
- Video trimming with FFmpeg.
- Email notifications for approved or rejected access requests.
- Role-based admin permissions.
- Production deployment with HTTPS and external object storage.

## License

This project is intended for academic and demonstration purposes. Add a license file before using it in a public or commercial environment.
