from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, Response
from file_processor import FileProcessor
from compliance_agent import ComplianceAgent
from docx import Document
import io

app = FastAPI()
processor = FileProcessor()
agent = ComplianceAgent()

@app.post("/upload-document/")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(('.pdf', '.docx')):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")
    
    try:
        content = await file.read()
        text = processor.process_file(file.filename, content)
        
        if not text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from document")
        
        report = agent.analyze_document(text)
        
        return JSONResponse({
            "filename": file.filename,
            "text_length": len(text),
            "compliance_report": report,
            "status": "success"
        })
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error processing document")

@app.post("/fix-document/")
async def fix_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(('.pdf', '.docx')):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")
    
    try:
        content = await file.read()
        original_text = processor.process_file(file.filename, content)
        
        if not original_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from document")
        
        fixed_text = agent.fix_document(original_text)
        
        if file.filename.lower().endswith('.docx'):
            doc = Document()
            paragraphs = fixed_text.split('\n')
            for para in paragraphs:
                if para.strip():
                    doc.add_paragraph(para)
            
            buffer = io.BytesIO()
            doc.save(buffer)
            buffer.seek(0)
            
            return Response(
                buffer.getvalue(),
                media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                headers={"Content-Disposition": f"attachment; filename=fixed_{file.filename}"}
            )
        else:
            return JSONResponse({
                "original_filename": file.filename,
                "fixed_text": fixed_text,
                "message": "PDF modification not supported, returning fixed text"
            })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error fixing document")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
