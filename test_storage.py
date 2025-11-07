#!/usr/bin/env python3
"""
Test script for Supabase Storage integration
"""
import sys
import os
sys.path.append(os.path.abspath("src"))

from face_recoginze_api.database.database import SupabaseClient

def test_storage_connection():
    """Test Supabase Storage connection"""
    print("Testing Supabase Storage connection...")
    
    try:
        client = SupabaseClient()
        print("✅ SupabaseClient initialized successfully")
        
        # Test with a simple text file
        test_content = b"Hello, Supabase Storage!"
        print("📤 Attempting to upload test file...")
        
        # Upload test file
        result = client.upload_image_to_storage(
            file_content=test_content,
            content_type="text/plain",
            file_extension="txt"
        )
        
        if result["success"]:
            print("✅ Upload successful!")
            print(f"   URL: {result['data']['url']}")
            print(f"   Filename: {result['data']['filename']}")
            
            # Clean up - delete the test file
            filename = result['data']['filename']
            print("🗑️ Cleaning up test file...")
            delete_result = client.delete_image_from_storage(filename)
            
            if delete_result["success"]:
                print("✅ Cleanup successful!")
            else:
                print(f"❌ Cleanup failed: {delete_result['error']}")
        else:
            print(f"❌ Upload failed: {result['error']}")
            
    except Exception as e:
        import traceback
        print(f"❌ Error: {e}")
        print("Stack trace:")
        traceback.print_exc()

if __name__ == "__main__":
    test_storage_connection()
