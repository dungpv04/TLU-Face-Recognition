from typing import List, Optional, Dict, Any
from ..database.database import SupabaseClient
from ..repositories.face_template_repository import FaceTemplateRepository
from ..DTOs.dtos import FaceTemplateCreate, FaceTemplateRead, FaceTemplateUpdate

class FaceTemplateService:
    def __init__(self, db_client: SupabaseClient):
        self.repository = FaceTemplateRepository(db_client)

    def create_face_template(self, face_template_data: FaceTemplateCreate) -> Dict[str, Any]:
        """Create a new face template"""
        result = self.repository.create(face_template_data)
        if result["success"]:
            return {"success": True, "data": FaceTemplateRead(**result["data"])}
        return result

    def get_face_template(self, face_template_id: int) -> Dict[str, Any]:
        """Get face template by ID"""
        result = self.repository.get_by_id(face_template_id)
        if result["success"] and result["data"]:
            return {"success": True, "data": FaceTemplateRead(**result["data"])}
        return result

    def get_face_templates_by_student(self, student_id: int) -> Dict[str, Any]:
        """Get all face templates for a student"""
        result = self.repository.get_by_student_id(student_id)
        if result["success"]:
            templates = [FaceTemplateRead(**template) for template in result["data"]]
            return {"success": True, "data": templates}
        return result

    def get_primary_face_template(self, student_id: int) -> Dict[str, Any]:
        """Get primary face template for a student"""
        result = self.repository.get_primary_by_student_id(student_id)
        if result["success"] and result["data"]:
            return {"success": True, "data": FaceTemplateRead(**result["data"])}
        return result

    def get_all_face_templates(self, skip: int = 0, limit: int = 100) -> Dict[str, Any]:
        """Get all face templates with pagination"""
        result = self.repository.get_all(skip, limit)
        if result["success"]:
            templates = [FaceTemplateRead(**template) for template in result["data"]]
            return {"success": True, "data": templates}
        return result

    def update_face_template(self, face_template_id: int, face_template_data: FaceTemplateUpdate) -> Dict[str, Any]:
        """Update face template"""
        result = self.repository.update(face_template_id, face_template_data)
        if result["success"] and result["data"]:
            return {"success": True, "data": FaceTemplateRead(**result["data"])}
        return result

    def delete_face_template(self, face_template_id: int) -> Dict[str, Any]:
        """Delete face template and associated image from storage"""
        # First get the face template to get the image URL
        template_result = self.repository.get_by_id(face_template_id)
        if template_result["success"] and template_result["data"]:
            image_path = template_result["data"].get("image_path")
            if image_path and "face_image/" in image_path:
                # Extract filename from URL
                filename = image_path.split("/face_image/")[-1]
                # Delete from storage
                self.repository.db_client.delete_image_from_storage(filename)
        
        # Delete the face template record
        return self.repository.delete(face_template_id)

    def get_all_with_encodings(self) -> Dict[str, Any]:
        """Get all face templates that have face encodings for recognition"""
        result = self.repository.get_all_with_encodings()
        if result["success"]:
            templates = [FaceTemplateRead(**template) for template in result["data"]]
            return {"success": True, "data": templates}
        return result
