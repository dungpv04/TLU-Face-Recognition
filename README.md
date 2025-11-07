# Face Recognition API

A simplified face recognition API using FaceNet, FAISS, and Supabase for storing face templates and images.

## Features

- Face detection using MTCNN
- Face encoding using FaceNet (512-dimensional embeddings)
- Fast face recognition using FAISS indexing
- Supabase integration for data storage and image storage
- Image storage in Supabase Storage bucket
- RESTful API with FastAPI
- Docker support

## Architecture

This API uses only the `face_templates` table in Supabase PostgreSQL with the following structure:

```sql
create table public.face_templates (
  id serial not null,
  student_id integer null,
  image_path character varying(255) not null,
  face_encoding public.vector null,
  is_primary boolean null default true,
  created_at timestamp with time zone null default now(),
  updated_at timestamp with time zone null default now(),
  constraint face_templates_pkey primary key (id)
);
```

## Setup

### 1. Environment Variables

Create a `.env` file with your Supabase credentials:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_KEY=your_supabase_service_key
```

### 2. Install Dependencies

Using UV (recommended):
```bash
# Install UV
pip install uv

# Create virtual environment
uv venv -p 3.12.5 .venv

# Activate virtual environment
source .venv/bin/activate  # On Linux/macOS
# .venv\Scripts\activate  # On Windows

# Install dependencies
uv pip install -r pyproject.toml
```

### 3. Run the Application

#### Direct Python execution:
```bash
uv run main.py
```

#### Using Docker:
```bash
docker-compose up --build
```

The API will be available at `http://127.0.0.1:8006`

## API Documentation

Access the interactive API documentation at:
- Swagger UI: `http://127.0.0.1:8006/docs`
- ReDoc: `http://127.0.0.1:8006/redoc`

## API Endpoints

### Face Templates
- `POST /api/v1/face-templates/` - Create a new face template
- `GET /api/v1/face-templates/{id}` - Get face template by ID
- `GET /api/v1/face-templates/student/{student_id}` - Get all face templates for a student
- `GET /api/v1/face-templates/student/{student_id}/primary` - Get primary face template for a student
- `PUT /api/v1/face-templates/{id}` - Update face template
- `DELETE /api/v1/face-templates/{id}` - Delete face template

### Image Upload & Recognition
- `POST /api/v1/face-templates/upload` - Upload image and create face template
- `POST /api/v1/face-templates/recognize` - Recognize face from uploaded image

### Health Check
- `GET /health` - Health check endpoint

## Usage Examples

### Upload and create face template:
```bash
curl -X POST "http://localhost:8006/api/v1/face-templates/upload" \
  -F "file=@path/to/image.jpg" \
  -F "student_id=123" \
  -F "is_primary=true"
```

### Recognize face:
```bash
curl -X POST "http://localhost:8006/api/v1/face-templates/recognize" \
  -F "file=@path/to/unknown_face.jpg" \
  -F "threshold=0.8"
```

## Dependencies

- FastAPI - Web framework
- SQLModel - Database ORM
- FaceNet (Keras) - Face encoding
- MTCNN - Face detection
- FAISS - Fast similarity search
- OpenCV - Image processing
- Supabase/PostgreSQL - Database with vector support

## Testing

Run tests using pytest:
```bash
pytest test/test.py -v
```

