import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import numpy as np
import faiss
import cv2 as cv
from mtcnn import MTCNN
from keras_facenet import FaceNet
from typing import Optional, Tuple, List
from ..DTOs.dtos import FaceTemplateCreate
from ..database.database import SupabaseClient
from ..repositories.face_template_repository import FaceTemplateRepository

class FaceRecognizeService:
    def __init__(self, db_client: SupabaseClient):
        self.db_client = db_client
        self.detector = MTCNN()
        self.facenet = FaceNet()
        self.index = None
        self.index_to_student_id = {}
        self.face_template_repository = FaceTemplateRepository(db_client)

    def init_faiss_index(self):
        """Initialize FAISS index with existing face templates"""
        result = self.face_template_repository.get_all_with_encodings()
        
        if result["success"] and len(result["data"]) > 0:
            face_templates = result["data"]
            
            try:
                # Extract encodings and student IDs with proper type conversion
                vectors = []
                student_ids = []
                
                for ft in face_templates:
                    face_encoding = ft["face_encoding"]
                    
                    # face_encoding should already be parsed to list by the database client
                    if isinstance(face_encoding, list):
                        # Convert all elements to float
                        try:
                            face_encoding = [float(x) for x in face_encoding]
                        except (ValueError, TypeError) as e:
                            print(f"Failed to convert face_encoding to float for template {ft['id']}: {e}")
                            continue
                    else:
                        print(f"Unexpected face_encoding type for template {ft['id']}: {type(face_encoding)}")
                        continue
                    
                    # Ensure we have the right number of dimensions (512 for FaceNet)
                    if len(face_encoding) != 512:
                        print(f"Invalid face_encoding dimension for template {ft['id']}: {len(face_encoding)}")
                        continue
                    
                    vectors.append(np.array(face_encoding, dtype=np.float32))
                    student_ids.append(ft["student_id"])
                
                if len(vectors) == 0:
                    print("No valid face encodings found for FAISS index")
                    return
                
                vectors = np.array(vectors)
                
                # Normalize vectors for cosine similarity
                faiss.normalize_L2(vectors)
                
                # Initialize FAISS Index with cosine similarity
                dimension = vectors.shape[1]
                self.index = faiss.IndexHNSWFlat(dimension, 32, faiss.METRIC_INNER_PRODUCT)
                
                # Add vectors to index
                self.index.add(vectors)
                
                # Map FAISS index to student_id
                self.index_to_student_id = {i: student_id for i, student_id in enumerate(student_ids)}
                
                print(f"✅ FAISS index initialized with {len(vectors)} face templates")
                
            except Exception as e:
                print(f"Error initializing FAISS index: {e}")
                import traceback
                traceback.print_exc()
                self.index = None

    def generate_face_embedding_from_image(self, image_path: str) -> Tuple[Optional[str], Optional[List[float]]]:
        """Generate face embedding from image file"""
        try:
            # Read image
            frame = cv.imread(image_path)
            if frame is None:
                return "Error: Could not read image file", None
                
            frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
            results = self.detector.detect_faces(frame_rgb)
            
            if not results:
                return "No face detected in image", None
                
            # Extract face region
            x, y, w, h = results[0]['box']
            face_img = frame[y: y+h, x: x+w]
            face_img = cv.resize(face_img, (160, 160))
            face_img = np.expand_dims(face_img, axis=0)
            
            # Generate embedding
            embedding = self.facenet.embeddings(face_img)
            return None, embedding.flatten().tolist()
            
        except Exception as e:
            return f"Error processing image: {str(e)}", None

    def recognize_face(self, image_path: str, threshold: float = 0.8) -> Tuple[Optional[str], Optional[dict]]:
        """Recognize face from image and return student_id with confidence"""
        if self.index is None:
            return "FAISS index not initialized", None
            
        error, face_encoding = self.generate_face_embedding_from_image(image_path)
        if error:
            return error, None
            
        # Search in FAISS index
        face_vector = np.array(face_encoding).astype('float32').reshape(1, -1)
        faiss.normalize_L2(face_vector)
        
        D, I = self.index.search(face_vector, 1)
        
        best_index = I[0][0]
        best_score = D[0][0]  # Cosine similarity score (0-1, higher is better)
        
        if best_score < threshold:
            return "Face not recognized", None
            
        student_id = self.index_to_student_id[best_index]
        
        # Convert similarity score to confidence percentage
        # Cosine similarity ranges from 0 to 1, where 1 is perfect match
        confidence = float(best_score * 100)  # Convert to percentage (0-100%)
        
        result = {
            "student_id": student_id,
            "confidence": round(confidence, 2),  # Round to 2 decimal places
            "similarity_score": float(best_score)  # Raw similarity score (0.0-1.0)
        }
        
        return None, result

    def add_face_template(self, student_id: int, image_path: str, is_primary: bool = True, image_url: str = None) -> Tuple[Optional[str], Optional[dict]]:
        """Add new face template for a student"""
        error, face_encoding = self.generate_face_embedding_from_image(image_path)
        if error:
            return error, None
            
        face_template_data = FaceTemplateCreate(
            student_id=student_id,
            image_path=image_url or image_path,  # Use Supabase URL if provided, otherwise local path
            face_encoding=face_encoding,
            is_primary=is_primary
        )
        
        try:
            result = self.face_template_repository.create(face_template_data)
            
            if result["success"]:
                # Add to FAISS index if it exists
                if self.index is not None:
                    self.add_to_faiss_index(student_id, face_encoding)
                    
                return None, result["data"]
            else:
                return result["error"], None
                
        except Exception as e:
            return f"Error creating face template: {str(e)}", None

    def add_to_faiss_index(self, student_id: int, vector: List[float]):
        """Add new vector to FAISS index"""
        if self.index is None:
            return
            
        new_vector = np.array(vector, dtype=np.float32).reshape(1, -1)
        faiss.normalize_L2(new_vector)
        
        # Add to FAISS
        self.index.add(new_vector)
        
        # Update mapping
        new_index = len(self.index_to_student_id)
        self.index_to_student_id[new_index] = student_id  