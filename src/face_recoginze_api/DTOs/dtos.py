from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ResponseMessage(BaseModel):
    status: str
    message: str
    code: Optional[int] = None
    data: Optional[object] = None

class ResponseSuccesss(BaseModel):
    detail: ResponseMessage

class FaceTemplateCreate(BaseModel):
    student_id: Optional[int] = None
    image_path: str
    face_encoding: Optional[List[float]] = None
    is_primary: Optional[bool] = True

class FaceTemplateRead(BaseModel):
    id: int
    student_id: Optional[int] = None
    image_path: str
    face_encoding: Optional[List[float]] = None
    is_primary: Optional[bool] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class FaceTemplateUpdate(BaseModel):
    student_id: Optional[int] = None
    image_path: Optional[str] = None
    face_encoding: Optional[List[float]] = None
    is_primary: Optional[bool] = None

class FaceRecognitionResult(BaseModel):
    student_id: int
    confidence: float  # Confidence percentage (0-100%)
    similarity_score: float  # Raw cosine similarity score (0.0-1.0)
    message: str
    
    class Config:
        schema_extra = {
            "example": {
                "student_id": 123,
                "confidence": 87.45,
                "similarity_score": 0.8745,
                "message": "Face recognized successfully"
            }
        }
