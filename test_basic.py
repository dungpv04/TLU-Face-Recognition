#!/usr/bin/env python3
"""
Simple test for Supabase connection
"""
import sys
import os
sys.path.append(os.path.abspath("src"))

def test_basic_connection():
    print("Testing basic Supabase connection...")
    
    try:
        from face_recoginze_api.database.database import supabase, settings
        print(f"✅ Imported Supabase client")
        print(f"📍 Supabase URL: {settings.supabase_url}")
        
        # Test basic table access
        result = supabase.table('face_templates').select("id").limit(1).execute()
        print(f"✅ Database connection successful")
        print(f"📊 Found {len(result.data)} records in face_templates table")
        
        # Test storage bucket listing
        print("🗂️ Testing storage access...")
        buckets = supabase.storage.list_buckets()
        print(f"📦 Available buckets: {[bucket.name for bucket in buckets]}")
        
    except Exception as e:
        import traceback
        print(f"❌ Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    test_basic_connection()
