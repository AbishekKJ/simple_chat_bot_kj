# 🎓 EdTech Chat Widget

An AI-powered chat widget for educational documents. Upload PDF, DOCX, or TXT files and ask questions about the content using OpenAI's GPT models.

## ✨ Features

- 📚 **Document Upload**: Support for PDF, DOCX, and TXT files
- 💬 **Real-time Chat**: WebSocket-based chat interface
- 🤖 **AI-Powered**: Uses OpenAI GPT for intelligent responses

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/edtech-chat-widget.git
   cd edtech-chat-widget
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   
   # Activate virtual environment
   # Windows:
   .venv\Scripts\activate
   # Mac/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy the example file
   cp .env.example .env
   
   # Edit .env file and add your OpenAI API key
   OPENAI_API_KEY=sk-proj-your-actual-openai-api-key-here
   ```

5. **Run the application**
   ```bash
   # Option 1: Direct Python
   python main.py
   
   # Option 2: Using uvicorn (recommended)
   uvicorn main:app --reload
   ```

6. **Open in browser**
   - API Server: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

## 💻 Using the Chat Widget

### Option 1: Use the Demo HTML
1. Open `demo.html` in your browser
2. Click the chat button (💬) in the bottom-right
3. Upload a document using the file input
4. Start asking questions about your document!

### Option 2: Integrate into Your Website
```html
<!-- Add this to your website -->
<script src="path/to/demo.html"></script>
```

## 🛠️ API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/docs` | GET | API documentation |
| `/upload-document` | POST | Upload document |
| `/chat` | POST | Send chat message |
| `/ws/{session_id}` | WebSocket | Real-time chat |

## 📁 Project Structure

```
edtech-chat-widget/
├── main.py                 # FastAPI application
├── config.py              # Configuration settings
├── models.py              # Pydantic models
├── exceptions.py          # Custom exceptions
├── document_processor.py  # Document text extraction
├── vector_store_manager.py # Vector database operations
├── connection_manager.py  # WebSocket connections
├── chat_service.py        # Chat business logic
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── demo.html             # Frontend demo
└── README.md             # This file
```

## ⚙️ Configuration

Edit the `.env` file to customize settings:

```env
OPENAI_API_KEY=your_openai_api_key_here
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
RETRIEVAL_K=3
LLM_TEMPERATURE=0.7
LLM_MODEL=gpt-3.5-turbo
HOST=0.0.0.0
PORT=8000
```

## 🧪 Testing

1. **Start the server**
   ```bash
   uvicorn main:app --reload
   ```

2. **Test API health**
   ```bash
   curl http://localhost:8000/health
   ```

3. **Upload a test document**
   - Use the `/docs` interface at http://localhost:8000/docs
   - Or use the demo HTML interface

4. **Test chat functionality**
   - Ask questions through the web interface
   - Check WebSocket connection in browser console

## 🚀 Deployment

### Deploy to Render.com (Recommended)

1. Push your code to GitHub
2. Connect your GitHub repo to [Render.com](https://render.com)
3. Set environment variable: `OPENAI_API_KEY`
4. Deploy!

### Deploy to Railway

1. Push to GitHub
2. Connect repo to [Railway.app](https://railway.app)
3. Add environment variables
4. Deploy automatically

## 🔧 Troubleshooting

### Common Issues

**"OpenAI API key not found"**
- Make sure `.env` file exists in the project root
- Verify your API key is correct
- Check that `python-dotenv` is installed

**"Module not found" errors**
- Activate your virtual environment
- Run `pip install -r requirements.txt`

**"FAISS installation failed"**
- Try: `pip install faiss-cpu`
- Or use conda: `conda install -c conda-forge faiss-cpu`

**WebSocket connection failed**
- Check if the server is running on the correct port
- Verify firewall settings
- Check browser console for errors

### Getting Help

- Check the API documentation at `/docs`
- Look at the health endpoint at `/health`
- Enable debug mode by setting `LOG_LEVEL=debug` in `.env`

## 📄 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if needed
5. Submit a pull request

## 📞 Support

If you encounter any issues or have questions, please open an issue on GitHub.

---

**Made with ❤️ for education**
