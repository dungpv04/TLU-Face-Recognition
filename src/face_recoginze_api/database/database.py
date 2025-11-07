import os
import uuid
from typing import List, Dict, Any, Optional
from pydantic_settings import BaseSettings
from supabase import create_client, Client

def parse_pgvector_string(vector_str: str) -> List[float]:
    """Parse pgvector string format '[1,2,3]' to list of floats"""
    if not vector_str:
        return []
    
    # Remove brackets and split by comma
    if vector_str.startswith('[') and vector_str.endswith(']'):
        vector_str = vector_str[1:-1]
    
    try:
        return [float(x.strip()) for x in vector_str.split(',') if x.strip()]
    except (ValueError, AttributeError):
        return []

def format_pgvector_list(vector_list: List[float]) -> str:
    """Format list of floats to pgvector string format '[1,2,3]'"""
    return f"[{','.join(map(str, vector_list))}]"

class Settings(BaseSettings):
    supabase_url: str
    supabase_key: str
    supabase_service_key: str

    class Config:
        env_file = ".env"

# Global settings instance
settings = Settings()

# Global Supabase client
supabase: Client = create_client(settings.supabase_url, settings.supabase_service_key)

class SupabaseClient:
    def __init__(self):
        self.client = supabase

    def create_face_template(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new face template"""
        try:
            # Handle face_encoding conversion for pgvector
            if 'face_encoding' in data and data['face_encoding'] is not None:
                face_encoding = data['face_encoding']
                if isinstance(face_encoding, list):
                    # Convert to pgvector format: [1,2,3] -> "[1,2,3]"
                    data['face_encoding'] = format_pgvector_list(face_encoding)
            
            result = self.client.table('face_templates').insert(data).execute()
            if result.data:
                created_data = result.data[0]
                # Parse face_encoding back to list for response
                if created_data.get('face_encoding'):
                    created_data['face_encoding'] = parse_pgvector_string(created_data['face_encoding'])
                return {"success": True, "data": created_data}
            return {"success": True, "data": None}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_face_template_by_id(self, template_id: int) -> Dict[str, Any]:
        """Get face template by ID"""
        try:
            result = self.client.table('face_templates').select("*").eq('id', template_id).execute()
            if result.data:
                data = result.data[0]
                # Parse face_encoding if it exists
                if data.get('face_encoding'):
                    data['face_encoding'] = parse_pgvector_string(data['face_encoding'])
                return {"success": True, "data": data}
            return {"success": True, "data": None}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_face_templates_by_student_id(self, student_id: int) -> Dict[str, Any]:
        """Get all face templates for a student"""
        try:
            result = self.client.table('face_templates').select("*").eq('student_id', student_id).execute()
            data = result.data
            # Parse face_encoding for each template
            for template in data:
                if template.get('face_encoding'):
                    template['face_encoding'] = parse_pgvector_string(template['face_encoding'])
            return {"success": True, "data": data}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_primary_face_template(self, student_id: int) -> Dict[str, Any]:
        """Get primary face template for a student"""
        try:
            result = self.client.table('face_templates').select("*").eq('student_id', student_id).eq('is_primary', True).execute()
            if result.data:
                data = result.data[0]
                # Parse face_encoding if it exists
                if data.get('face_encoding'):
                    data['face_encoding'] = parse_pgvector_string(data['face_encoding'])
                return {"success": True, "data": data}
            return {"success": True, "data": None}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_all_face_templates(self, skip: int = 0, limit: int = 100) -> Dict[str, Any]:
        """Get all face templates with pagination"""
        try:
            result = self.client.table('face_templates').select("*").range(skip, skip + limit - 1).execute()
            data = result.data
            # Parse face_encoding for each template
            for template in data:
                if template.get('face_encoding'):
                    template['face_encoding'] = parse_pgvector_string(template['face_encoding'])
            return {"success": True, "data": data}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def update_face_template(self, template_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update face template"""
        try:
            # Remove None values
            update_data = {k: v for k, v in data.items() if v is not None}
            
            # Handle face_encoding conversion for pgvector
            if 'face_encoding' in update_data and update_data['face_encoding'] is not None:
                face_encoding = update_data['face_encoding']
                if isinstance(face_encoding, list):
                    # Convert to pgvector format: [1,2,3] -> "[1,2,3]"
                    update_data['face_encoding'] = format_pgvector_list(face_encoding)
            
            result = self.client.table('face_templates').update(update_data).eq('id', template_id).execute()
            if result.data:
                updated_data = result.data[0]
                # Parse face_encoding back to list for response
                if updated_data.get('face_encoding'):
                    updated_data['face_encoding'] = parse_pgvector_string(updated_data['face_encoding'])
                return {"success": True, "data": updated_data}
            return {"success": True, "data": None}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_face_template(self, template_id: int) -> Dict[str, Any]:
        """Delete face template"""
        try:
            result = self.client.table('face_templates').delete().eq('id', template_id).execute()
            return {"success": True, "data": result.data}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_all_with_encodings(self) -> Dict[str, Any]:
        """Get all face templates that have face encodings"""
        try:
            result = self.client.table('face_templates').select("*").not_.is_('face_encoding', 'null').execute()
            data = result.data
            # Parse face_encoding for each template
            for template in data:
                if template.get('face_encoding'):
                    template['face_encoding'] = parse_pgvector_string(template['face_encoding'])
            return {"success": True, "data": data}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def upload_image_to_storage(self, file_content: bytes, content_type: str, file_extension: str) -> Dict[str, Any]:
        """Upload image file to Supabase Storage"""
        try:
            # Generate unique filename
            filename = f"{uuid.uuid4()}.{file_extension}"
            
            # Upload to face_image bucket
            result = self.client.storage.from_("face_image").upload(
                path=filename,
                file=file_content,
                file_options={
                    "content-type": content_type,
                    "upsert": False  # Don't overwrite existing files
                }
            )
            
            if result:
                # Generate public URL
                public_url = f"{settings.supabase_url}/storage/v1/object/public/face_image/{filename}"
                return {
                    "success": True, 
                    "data": {
                        "filename": filename,
                        "url": public_url,
                        "path": filename
                    }
                }
            else:
                return {"success": False, "error": "Failed to upload file"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_image_from_storage(self, filename: str) -> Dict[str, Any]:
        """Delete image file from Supabase Storage"""
        try:
            result = self.client.storage.from_("face_image").remove([filename])
            return {"success": True, "data": result}
        except Exception as e:
            return {"success": False, "error": str(e)}

# Global database client instance
db_client = SupabaseClient()

def get_db_client() -> SupabaseClient:
    """Get database client for dependency injection"""
    return db_client

def verify_connection() -> bool:
    """Verify Supabase connection"""
    try:
        # Try to fetch one record to test connection
        result = supabase.table('face_templates').select("id").limit(1).execute()
        return True
    except Exception as e:
        print(f"Failed to connect to Supabase: {e}")
        return False