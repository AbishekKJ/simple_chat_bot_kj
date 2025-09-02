import json
import traceback
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from chat_service import ChatService
from config import settings
from connection_manager import ConnectionManager
from document_processor import DocumentProcessor
from exceptions import DocumentProcessingError
from models import ChatMessage, ChatResponse, DocumentInfo
from vector_store_manager import PersistentVectorStoreManager

# Initialize FastAPI app
app = FastAPI(
    title='EdTech Chat Widget API',
    description='A clean, scalable API for document-based chat functionality',
    version='1.0.0'
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*']
)

# Initialize services
document_processor = DocumentProcessor()
vector_store_manager = PersistentVectorStoreManager()
connection_manager = ConnectionManager()
chat_service = ChatService(vector_store_manager)


@app.post('/upload-document', response_model=DocumentInfo)
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a document for chat functionality."""
    try:
        content = await
        file.read()
        chunks = document_processor.process_document(content, file.filename)
        doc_id = vector_store_manager.add_document(chunks, file.filename)

        return DocumentInfo(
            filename=file.filename,
            doc_id=doc_id,
            processed_at=datetime.now(),
            chunk_count=len(chunks)
        )

    except Exception as e:
        traceback.print_exc()
        raise DocumentProcessingError(str(e))


@app.post('/chat', response_model=ChatResponse)
async def chat(chat_message: ChatMessage):
    """Process a chat message and return AI response."""
    try:
        return chat_service.process_chat_message(chat_message)
    except Exception as e:
        traceback.print_exc()
        raise DocumentProcessingError(str(e))


@app.websocket('/ws/{session_id}')
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time chat functionality."""
    await
    connection_manager.connect(websocket, session_id)
    try:
        while True:
            data = await
            websocket.receive_text()
            message_data = json.loads(data)

            chat_message = ChatMessage(
                message=message_data['message'],
                session_id=session_id
            )

            if vector_store_manager.is_ready():
                result = vector_store_manager.query(chat_message.message)
                response = {
                    'response': result['response'],
                    'sources': result['sources'],
                    'timestamp': datetime.now().isoformat()
                }
            else:
                response = {
                    'response': 'Please upload a document first to start chatting!',
                    'sources': [],
                    'timestamp': datetime.now().isoformat()
                }

            await
            connection_manager.send_json_message(response, session_id)

    except WebSocketDisconnect:
        connection_manager.disconnect(websocket, session_id)
    except Exception as e:
        traceback.print_exc()


@app.get('/')
async def get_demo_page():
    """Serve the demo HTML page."""
    html_file = Path('static/demo.html')
    if html_file.exists():
        with open(html_file, 'r', encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>EdTech Chat API</h1><p>Upload documents and chat!</p>")


@app.get('/health')
async def health_check():
    """Health check endpoint."""
    return {
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'documents_loaded': len(vector_store_manager.document_chunks)
    }


if __name__ == '__main__':
    import uvicorn

    uvicorn.run(
        app,
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )
