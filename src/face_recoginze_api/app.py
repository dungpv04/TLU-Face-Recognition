from fastapi import FastAPI
from face_recoginze_api.routers import face_templates
from fastapi.middleware.cors import CORSMiddleware
from face_recoginze_api.database.database import verify_connection

origins = [
    "http://localhost",
    "http://localhost:3000",
    "https://yourdomain.com",
    "*",
]

app = FastAPI(title="Face Recognition API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Verify Supabase connection on startup
@app.on_event("startup")
def startup_event():
    if verify_connection():
        print("✅ Successfully connected to Supabase!")
    else:
        print("❌ Failed to connect to Supabase!")

app.include_router(
    face_templates.router,
    prefix="/api/v1",
    tags=["Face Templates"],
)

@app.get("/")
async def root():
    return {"message": "Face Recognition API is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}