from fastapi import HTTPException


class DocumentProcessingError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=500, detail=f"Document processing failed: {detail}")


class UnsupportedFileTypeError(HTTPException):
    def __init__(self, file_type: str):
        super().__init__(status_code=400, detail=f"Unsupported file type: {file_type}")


class NoDocumentsError(HTTPException):
    def __init__(self):
        super().__init__(status_code=400, detail="No documents uploaded. Please upload a document first.")
