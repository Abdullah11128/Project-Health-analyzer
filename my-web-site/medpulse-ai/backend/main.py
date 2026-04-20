from fastapi import FastAPI, File, UploadForm, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
import uuid
import json
from datetime import datetime

app = FastAPI(title="MedPulse AI Backend")

# In-memory storage for demo
users_db = {
    "doctor1": {
        "username": "doctor1",
        "full_name": "دكتور أحمد علي",
        "hashed_password": "hashed_password_1",  # In real app, use proper hashing
        "role": "analyzer",
        "disabled": False,
    },
    "trainer1": {
        "username": "trainer1",
        "full_name": "مدرب محمد حسن",
        "hashed_password": "hashed_password_2",
        "role": "viewer",
        "disabled": False,
    }
}

# Fake token generation
def create_access_token(data: dict):
    # In real app, use JWT
    return "fake_token_" + str(uuid.uuid4())

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

class Token(BaseModel):
    access_token: str
    token_type: str

class User(BaseModel):
    username: str
    full_name: str
    role: str
    disabled: Optional[bool] = None

class UserInDB(User):
    hashed_password: str

def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)

def fake_authenticate_user(db, username: str, password: str):
    user = get_user(db, username)
    if not user:
        return False
    # In real app: verify hashed password
    if user.hashed_password != f"hashed_password_{user.username[-1]}":
        return False
    return user

async def get_current_user(token: str = Depends(oauth2_scheme)):
    # Simplified: just check if token starts with fake_token_
    if not token.startswith("fake_token_"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # Extract username from token (for demo)
    username = token.split("_")[-1] if "_" in token else "doctor1"
    user = get_user(users_db, username)
    if not user:
        raise HTTPException(status_code=400, detail="User not found")
    return user

@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_authenticate_user(users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me", response_model=User)
async def read_users_me(current_user: UserInDB = Depends(get_current_user)):
    return current_user

# Medical data models
class VitalSigns(BaseModel):
    blood_pressure: str
    heart_rate: int
    respiratory_rate: int
    temperature: float
    oxygen_saturation: int

class LabTest(BaseModel):
    name: str
    value: float
    unit: str
    status: str  # normal, high, low, critical
    reference_range: Optional[str] = None

class LabCategory(BaseModel):
    name: str
    tests: List[LabTest]

class MedicalHistory(BaseModel):
    past_conditions: str
    allergies: str
    current_medications: str
    family_history: str

class RiskFactor(BaseModel):
    name: str
    level: str
    description: str

class RiskAssessment(BaseModel):
    overall_level: str
    factors: List[RiskFactor]

class LifestyleRecommendations(BaseModel):
    nutrition: List[str]
    lifestyle: List[str]

class SportsMetrics(BaseModel):
    recovery_rate: Optional[float] = None
    muscle_to_fat_ratio: Optional[float] = None
    cardio_fitness: Optional[str] = None
    muscular_strength: Optional[str] = None

class ReportRequest(BaseModel):
    patient_name: str
    patient_id: str
    patient_age: int
    patient_gender: str
    examination_date: str
    date_of_birth: str
    vital_signs: VitalSigns
    lab_results: List[LabCategory]
    medical_history: MedicalHistory
    risk_assessment: RiskAssessment
    lifestyle_recommendations: LifestyleRecommendations
    sports_metrics: Optional[SportsMetrics] = None

class GeneratedReport(BaseModel):
    id: str
    patient_name: str
    generated_at: str
    health_summary: str
    detailed_analysis: str
    recovery_plan: str
    conclusion_next_steps: str

# In-memory storage for reports
reports_db = {}

@app.post("/upload-and-analyze")
async def upload_and_analyze_report(
    request: ReportRequest
    # current_user: UserInDB = Depends(get_current_user)  # Removed for direct access
):
    # Simulate OCR and AI analysis
    report_id = str(uuid.uuid4())
    
    # Generate mock analysis based on input
    health_summary = f"ملخص صحي لـ {request.patient_name}: بناءً على الفحص الشامل، تظهر المؤشرات الحيوية حالة {request.risk_assessment.overall_level} للخطر."
    
    detailed_analysis = """
    تحليل مفصل:
    - تظهر نتائج الفحص المخبري بعض الانحرافات عن المعدلات الطبيعية التي تتطلب متابعة.
    - التاريخ المرضي يشير إلى الحاجة لمراقبة مستمرة لبعض المؤشرات.
    - التقييم العام للمخاطر يتماشى مع النتائج المخبرية والسريرية.
    """
    
    recovery_plan = """
    خطة التعافي المقترحة:
    1. متابعة دورية مع الطبيب المختص كل 3 أشهر.
    2. تعديل النظام الغذائي لتقليل intake من الدهون والسكريات.
    3. ممارسة تمارين هوائية معتدلة 3 مرات أسبوعياً.
    4. متابعة مستويات الضغط والسكر في البيت.
    """
    
    conclusion_next_steps = """
    الاستنتاج والخطوات التالية:
    - يتطلب الوضع متابعة مستمرة وتعديل في نمط الحياة.
    - يُوصى بإعادة الفحص بعد 3 أشهر لتقييم فعالية التدخلات.
    - في حال ظهور أي أعراض جديدة، يجب مراجعة الطبيب فوراً.
    """
    
    report = GeneratedReport(
        id=report_id,
        patient_name=request.patient_name,
        generated_at=datetime.now().isoformat(),
        health_summary=health_summary,
        detailed_analysis=detailed_analysis,
        recovery_plan=recovery_plan,
        conclusion_next_steps=conclusion_next_steps
    )
    
    reports_db[report_id] = report
    
    return report

@app.get("/reports/{report_id}")
async def get_report(
    report_id: str
    # current_user: UserInDB = Depends(get_current_user)  # Removed
):
    if report_id not in reports_db:
        raise HTTPException(status_code=404, detail="Report not found")
    return reports_db[report_id]

@app.get("/reports")
async def list_reports(
    # current_user: UserInDB = Depends(get_current_user)  # Removed
):
    return list(reports_db.values())

# Health check
@app.get("/")
async def root():
    return {"message": "MedPulse AI API is running"}