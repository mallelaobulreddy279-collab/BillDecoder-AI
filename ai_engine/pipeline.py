from .ocr.extractor import extract_text
from .bill_parser.text_parser import parse
from .verification.total_verifier import verify

def run(data: bytes):
    bill = parse(extract_text(data))
    return {"bill": bill, "result": verify(bill)}
