from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from typing import List
from ..database.database import get_db_client, SupabaseClient
from ..services.face_template_service import FaceTemplateService
from ..services.face_recognize_service import FaceRecognizeService
from ..DTOs.dtos import FaceTemplateCreate, FaceTemplateRead, FaceTemplateUpdate, ResponseMessage, FaceRecognitionResult
import os
import uuid

router = APIRouter(prefix="/face-templates", tags=["Face Templates"])

@router.get("/{face_template_id}", response_model=FaceTemplateRead)
def get_face_template(
    face_template_id: int,
    db_client: SupabaseClient = Depends(get_db_client)
):
    """Get face template by ID"""
    service = FaceTemplateService(db_client)
    result = service.get_face_template(face_template_id)
    
    if result["success"] and result["data"]:
        return result["data"]
    else:
        raise HTTPException(status_code=404, detail="Face template not found")

@router.get("/student/{student_id}", response_model=List[FaceTemplateRead])
def get_face_templates_by_student(
    student_id: int,
    db_client: SupabaseClient = Depends(get_db_client)
):
    """Get all face templates for a student"""
    service = FaceTemplateService(db_client)
    result = service.get_face_templates_by_student(student_id)
    
    if result["success"]:
        return result["data"]
    else:
        raise HTTPException(status_code=400, detail=result["error"])

@router.get("/student/{student_id}/primary", response_model=FaceTemplateRead)
def get_primary_face_template(
    student_id: int,
    db_client: SupabaseClient = Depends(get_db_client)
):
    """Get primary face template for a student"""
    service = FaceTemplateService(db_client)
    result = service.get_primary_face_template(student_id)
    
    if result["success"] and result["data"]:
        return result["data"]
    else:
        raise HTTPException(status_code=404, detail="Primary face template not found")

@router.get("/", response_model=List[FaceTemplateRead])
def get_all_face_templates(
    skip: int = 0,
    limit: int = 100,
    db_client: SupabaseClient = Depends(get_db_client)
):
    """Get all face templates with pagination"""
    service = FaceTemplateService(db_client)
    result = service.get_all_face_templates(skip, limit)
    
    if result["success"]:
        return result["data"]
    else:
        raise HTTPException(status_code=400, detail=result["error"])

@router.put("/{face_template_id}", response_model=FaceTemplateRead)
def update_face_template(
    face_template_id: int,
    face_template_update: FaceTemplateUpdate,
    db_client: SupabaseClient = Depends(get_db_client)
):
    """Update face template"""
    service = FaceTemplateService(db_client)
    result = service.update_face_template(face_template_id, face_template_update)
    
    if result["success"] and result["data"]:
        return result["data"]
    else:
        raise HTTPException(status_code=404, detail="Face template not found")

@router.delete("/{face_template_id}")
def delete_face_template(
    face_template_id: int,
    db_client: SupabaseClient = Depends(get_db_client)
):
    """Delete face template"""
    service = FaceTemplateService(db_client)
    result = service.delete_face_template(face_template_id)
    
    if result["success"]:
        return {"message": "Face template deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="Face template not found")

@router.post("/upload")
async def upload_and_create_face_template(
    student_id: int,
    is_primary: bool = True,
    file: UploadFile = File(...),
    db_client: SupabaseClient = Depends(get_db_client)
):
    """Upload image to Supabase Storage and create face template"""
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        # Read file content
        file_content = await file.read()
        file_extension = file.filename.split('.')[-1] if file.filename else 'jpg'
        
        # Upload to Supabase Storage
        upload_result = db_client.upload_image_to_storage(
            file_content=file_content,
            content_type=file.content_type,
            file_extension=file_extension
        )
        
        if not upload_result["success"]:
            raise HTTPException(status_code=500, detail=f"Failed to upload image: {upload_result['error']}")
        
        storage_data = upload_result["data"]
        
        # Create temporary file for face recognition processing
        temp_dir = "temp"
        os.makedirs(temp_dir, exist_ok=True)
        temp_filename = f"{uuid.uuid4()}.{file_extension}"
        temp_path = os.path.join(temp_dir, temp_filename)
        
        with open(temp_path, "wb") as temp_file:
            temp_file.write(file_content)
        
        # Create face template with face recognition
        face_service = FaceRecognizeService(db_client)
        error, face_template = face_service.add_face_template(
            student_id, 
            temp_path, 
            is_primary, 
            image_url=storage_data["url"]
        )
        
        # Clean up temporary file
        os.remove(temp_path)
        
        if error:
            # Clean up uploaded image from storage if face recognition failed
            filename = storage_data["filename"]
            db_client.delete_image_from_storage(filename)
            raise HTTPException(status_code=400, detail=error)
            
        return face_template
        
    except HTTPException:
        raise
    except Exception as e:
        # Clean up temporary file on error
        if 'temp_path' in locals() and os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/recognize", response_model=FaceRecognitionResult)
async def recognize_face(
    file: UploadFile = File(...),
    threshold: float = 0.8,
    db_client: SupabaseClient = Depends(get_db_client)
):
    """Recognize face from uploaded image and return confidence score"""
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Create temporary file
    temp_dir = "temp"
    os.makedirs(temp_dir, exist_ok=True)
    
    file_extension = file.filename.split('.')[-1]
    temp_filename = f"{uuid.uuid4()}.{file_extension}"
    temp_path = os.path.join(temp_dir, temp_filename)
    
    try:
        # Save temporary file
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Recognize face
        face_service = FaceRecognizeService(db_client)
        face_service.init_faiss_index()  # Initialize index
        
        error, recognition_result = face_service.recognize_face(temp_path, threshold)
        
        # Clean up temporary file
        os.remove(temp_path)
        
        if error:
            raise HTTPException(status_code=404, detail=error)
            
        return {
            "student_id": recognition_result["student_id"],
            "confidence": recognition_result["confidence"],
            "similarity_score": recognition_result["similarity_score"],
            "message": "Face recognized successfully"
        }
        
    except Exception as e:
        # Clean up temporary file on error
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=500, detail=str(e))
