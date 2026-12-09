import os
import json

from google import genai
from google.genai import types
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional

from ai_agents import run_all_agents
from auth import router as auth_router

load_dotenv()

app = FastAPI(
    title="CargoPilot Backend",
    description="AI Powered Logistics Automation Platform",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth_router)

# ===== Gemini init (new SDK) =====
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
gemini_client = None
if GEMINI_API_KEY:
    gemini_client = genai.Client(api_key=GEMINI_API_KEY)
    print("✅ Gemini AI initialized")
else:
    print("⚠️ GEMINI_API_KEY not found — Scanner disabled")


@app.get("/")
async def home():
    return {"success": True, "message": "CargoPilot Backend Connected!",
            "status": "Running"}


@app.get("/health")
async def health():
    return {"success": True, "status": "Healthy",
            "gemini_ready": gemini_client is not None}


class ShipmentData(BaseModel):
    shipment_id: str
    details: str


@app.post("/extension/capture")
async def capture_shipment(data: ShipmentData):
    return {"success": True, "message": "Shipment received",
            "shipment_id": data.shipment_id, "details": data.details}


class AIShipmentRequest(BaseModel):
    shipment_id: str
    invoice: dict = Field(default_factory=dict)
    packing_list: dict = Field(default_factory=dict)
    document_text: Optional[str] = None
    missing_documents: list = Field(default_factory=list)


@app.post("/ai/analyze")
async def analyze_shipment(data: AIShipmentRequest):
    try:
        result = await run_all_agents(data.model_dump())
        return {"success": True, "shipment_id": data.shipment_id,
                "ai_analysis": result}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"AI failed: {str(e)}")


DOCUMENT_PROMPTS = {
    "invoice": """Extract INVOICE data. Return ONLY valid JSON:
    {"document_type":"invoice","invoice_number":"","invoice_date":"",
     "seller_name":"","buyer_name":"","total_amount":"","currency":"",
     "line_items":[{"description":"","quantity":"","unit_price":""}]}""",

    "packing_list": """Extract PACKING LIST data. Return ONLY valid JSON:
    {"document_type":"packing_list","packing_list_number":"","date":"",
     "shipper":"","consignee":"","total_packages":"","total_weight":"",
     "items":[{"description":"","quantity":"","weight":""}]}""",

    "bill_of_lading": """Extract BILL OF LADING data. Return ONLY valid JSON:
    {"document_type":"bill_of_lading","bl_number":"","date":"","shipper":"",
     "consignee":"","notify_party":"","vessel_name":"","port_of_loading":"",
     "port_of_discharge":"","total_weight":"","description_of_goods":""}"""
}


def _clean_ai_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.lower().startswith("json"):
            text = text[4:]
        text = text.strip()
    return json.loads(text)


@app.post("/extension/scan-document")
async def scan_document(
    file: UploadFile = File(...),
    document_type: str = Form(...)
):
    if document_type not in DOCUMENT_PROMPTS:
        raise HTTPException(400, f"Unsupported type: {document_type}")
    if gemini_client is None:
        raise HTTPException(503, "Gemini not configured (check .env)")

    allowed = ["image/jpeg", "image/png", "image/webp", "application/pdf"]
    if file.content_type not in allowed:
        raise HTTPException(400, f"Unsupported file: {file.content_type}")

    try:
        file_bytes = await file.read()
        if not file_bytes:
            raise HTTPException(400, "Empty file")
        if len(file_bytes) > 20 * 1024 * 1024:
            raise HTTPException(413, "File too large (max 20MB)")

        response = gemini_client.models.generate_content(
            model="gemini-1.5-flash",
            contents=[
                DOCUMENT_PROMPTS[document_type],
                types.Part.from_bytes(
                    data=file_bytes,
                    mime_type=file.content_type
                )
            ]
        )

        extracted = _clean_ai_json(response.text)

        return {"success": True, "document_type": document_type,
                "extracted_data": extracted}

    except json.JSONDecodeError:
        raise HTTPException(502, "AI returned invalid JSON. Try clearer image.")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))


REQUIRED_DOCUMENTS = {
    "domestic": ["invoice", "packing_list"],
    "international": ["invoice", "packing_list", "bill_of_lading"]
}


@app.post("/extension/check-documents")
async def check_documents(
    shipment_type: str = Form("international"),
    uploaded_documents: str = Form(...)
):
    required = REQUIRED_DOCUMENTS.get(shipment_type)
    if not required:
        raise HTTPException(400, "Invalid shipment_type")

    uploaded = [d.strip().lower() for d in uploaded_documents.split(",") if d.strip()]
    missing = [d for d in required if d not in uploaded]
    complete = len(missing) == 0

    return {
        "success": True, "shipment_type": shipment_type,
        "required": required, "uploaded": uploaded,
        "missing_documents": missing, "is_complete": complete,
        "message": "All documents present ✅" if complete
                   else f"Missing: {', '.join(missing)}"
    }


@app.on_event("startup")
async def startup():
    print("===================================")
    print("🚀 CargoPilot Backend Started")
    print("📘 Docs: http://127.0.0.1:8000/docs")
    print("🔍 Scanner:", "✅ ready" if gemini_client else "❌ no key")
    print("===================================")