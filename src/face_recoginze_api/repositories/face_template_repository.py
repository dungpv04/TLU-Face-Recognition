from typing import List, Optional, Dict, Any
from ..database.database import SupabaseClient
from ..DTOs.dtos import FaceTemplateCreate, FaceTemplateUpdate

class FaceTemplateRepository:
    def __init__(self, db_client: SupabaseClient):
        self.db_client = db_client

    def create(self, face_template_data: FaceTemplateCreate) -> Dict[str, Any]:
        """Create a new face template"""
        data = face_template_data.model_dump(exclude_unset=True)
        return self.db_client.create_face_template(data)

    def get_by_id(self, face_template_id: int) -> Dict[str, Any]:
        """Get face template by ID"""
        return self.db_client.get_face_template_by_id(face_template_id)

    def get_by_student_id(self, student_id: int) -> Dict[str, Any]:
        """Get all face templates for a student"""
        return self.db_client.get_face_templates_by_student_id(student_id)

    def get_primary_by_student_id(self, student_id: int) -> Dict[str, Any]:
        """Get primary face template for a student"""
        return self.db_client.get_primary_face_template(student_id)

    def get_all(self, skip: int = 0, limit: int = 100) -> Dict[str, Any]:
        """Get all face templates with pagination"""
        return self.db_client.get_all_face_templates(skip, limit)

    def update(self, face_template_id: int, face_template_data: FaceTemplateUpdate) -> Dict[str, Any]:
        """Update face template"""
        data = face_template_data.model_dump(exclude_unset=True)
        return self.db_client.update_face_template(face_template_id, data)

    def delete(self, face_template_id: int) -> Dict[str, Any]:
        """Delete face template"""
        return self.db_client.delete_face_template(face_template_id)

    def get_all_with_encodings(self) -> Dict[str, Any]:
        """Get all face templates that have face encodings"""
        return self.db_client.get_all_with_encodings()
