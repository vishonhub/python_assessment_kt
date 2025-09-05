import unittest
import io
from file_processor import FileProcessor
from compliance_agent import ComplianceAgent
from fastapi.testclient import TestClient
from api_server import app
from docx import Document

class TestFileProcessor(unittest.TestCase):
    def setUp(self):
        self.processor = FileProcessor()
    
    def test_docx_processing(self):
        doc = Document()
        doc.add_paragraph("This is a test document.")
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        
        text = self.processor.extract_text_from_docx(buffer.getvalue())
        self.assertIn("test document", text)
    
    def test_unsupported_format(self):
        with self.assertRaises(ValueError):
            self.processor.process_file("test.txt", b"content")

class TestComplianceAgent(unittest.TestCase):
    def setUp(self):
        self.agent = ComplianceAgent()
    
    def test_grammar_check(self):
        text = "This are a test sentence with grammar error."
        issues = self.agent.check_grammar(text)
        self.assertGreater(len(issues), 0)
    
    def test_document_analysis(self):
        text = "This is a well-written sentence."
        report = self.agent.analyze_document(text)
        self.assertIn('total_issues', report)
        self.assertIn('compliance_score', report)
    
    def test_document_fixing(self):
        text = "This are incorrect grammar."
        fixed = self.agent.fix_document(text)
        self.assertIsInstance(fixed, str)

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
    
    def test_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
    
    def create_test_docx(self):
        doc = Document()
        doc.add_paragraph("This is a test document with some content.")
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
    
    def test_document_upload(self):
        docx_content = self.create_test_docx()
        response = self.client.post(
            "/upload-document/",
            files={"file": ("test.docx", docx_content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
        )
        self.assertEqual(response.status_code, 200)
    
    def test_unsupported_file_type(self):
        response = self.client.post(
            "/upload-document/",
            files={"file": ("test.txt", b"content", "text/plain")}
        )
        self.assertEqual(response.status_code, 400)

if __name__ == "__main__":
    unittest.main()
