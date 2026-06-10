from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import os
import sys

sys.path.append(os.path.dirname(__file__))

from utils.extract_engine import (
    run_document_extraction,
    MOCK_DOCUMENTS
)

app = FastAPI(
    title="DocuExtract Document Intelligence Hub",
    description="Spatial parsing engine for extracting unstructured tables and invoice values from PDFs.",
    version="1.0.0"
)

class ExtractionRequest(BaseModel):
    preset_id: str = Field(..., description="ID of the document template preset to extract")

@app.get("/api/presets")
def get_presets():
    """Retrieve list of available document intelligence presets."""
    return [
        {"id": k, "title": v["title"], "type": v["type"]}
        for k, v in MOCK_DOCUMENTS.items()
    ]

@app.post("/api/extract")
def extract_document(req: ExtractionRequest):
    """Execute spatial line clustering and regex OCR extraction on a target preset."""
    report = run_document_extraction(req.preset_id)
    if not report:
        raise HTTPException(status_code=404, detail="Preset template document not found.")
    return report

@app.post("/api/upload")
def upload_custom_file(file: UploadFile = File(...)):
    """
    Simulated custom file processor.
    - Captures file, maps it to a close template profile, and runs OCR spatial parsing.
    """
    # Simply determine a mock profile based on filename extensions
    filename = file.filename.lower()
    preset_id = "acme_retail_invoice"
    if "receipt" in filename or "hotel" in filename:
        preset_id = "corporate_travel_receipt"
    elif "intake" in filename or "medical" in filename or "form" in filename:
        preset_id = "medica_intake_form"
        
    report = run_document_extraction(preset_id)
    # Add upload header warning/indicator
    report["title"] = f"Uploaded File: {file.filename} (OCR Auto-Mapped to {report['title']})"
    return report

# Serve HTML Frontend
@app.get("/")
def serve_index():
    return FileResponse(os.path.join(os.path.dirname(__file__), 'static', 'index.html'))

# Mount static folder
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), 'static')), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
