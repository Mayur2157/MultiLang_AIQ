# BharatQA - Multilingual PDF Q&A System

A professional, production-ready multilingual document Q&A system powered by Ollama and local AI processing.

## 🚀 Features

- **🤖 Local AI Processing**: Uses Ollama models with TF-IDF fallback
- **🌍 Multilingual**: Supports Hindi, Marathi, Telugu, and English
- **📄 Multi-Format**: Process PDF, DOCX, and TXT files
- **⚡ Smart Caching**: 10-100x faster repeated queries
- **📦 Batch Processing**: Upload multiple documents simultaneously
- **📊 Quality Metrics**: Automatic answer evaluation (BLEU, ROUGE, semantic similarity)
- **🔒 Privacy-First**: All processing done locally, no external APIs
- **💾 Vector Search**: Semantic search using ChromaDB

---

## 📁 Project Structure

```
BharatQA/
├── src/                          # Source code
│   ├── models/                   # Database models
│   │   ├── document.py
│   │   └── qa_interaction.py
│   ├── services/                 # Business logic
│   │   ├── ai_service.py        # AI client
│   │   ├── cache_service.py     # Embedding cache
│   │   ├── document_service.py  # Document processing
│   │   ├── evaluation_service.py# Quality metrics
│   │   ├── language_service.py  # Language detection
│   │   └── vector_service.py    # Vector store
│   ├── routes/                   # API endpoints
│   │   ├── documents.py         # Document management
│   │   ├── qa.py                # Q&A endpoints
│   │   └── analytics.py         # Analytics
│   ├── utils/                    # Utilities
│   ├── app.py                    # Flask factory
│   └── config.py                 # Configuration
├── templates/                    # HTML templates
├── static/                       # CSS, JS, images
├── docs/                         # Documentation
├── tests/                        # Test suite
├── scripts/                      # Utility scripts
├── run.py                        # Entry point
├── requirements.txt
└── config.json
```

---

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- Ollama installed and running
- 4GB+ RAM recommended

### Step 1: Install Ollama

**Windows:**
```bash
winget install Ollama.Ollama
```

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Step 2: Pull Ollama Model

```bash
ollama serve  # Start Ollama
ollama pull llama3.2:3b  # Pull model
```

### Step 3: Install Dependencies

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (macOS/Linux)
source .venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### Step 4: Configure Environment

Create `.env` file:

```bash
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b

# Flask Configuration
FLASK_ENV=development
SESSION_SECRET=your-secret-key-here

# Optional: Database
DATABASE_URL=sqlite:///instance/bharatqa.db
```

### Step 5: Run Application

```bash
python run.py
```

Visit: http://localhost:5000

---

## 📖 Usage

### Upload Documents

**Single upload:**
```bash
curl -X POST http://localhost:5000/upload \
  -F "file=@document.pdf"
```

**Batch upload:**
```bash
curl -X POST http://localhost:5000/batch_upload \
  -F "files[]=@doc1.pdf" \
  -F "files[]=@doc2.docx" \
  -F "files[]=@doc3.txt"
```

### Ask Questions

```bash
curl -X POST http://localhost:5000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "doc_id": 1,
    "question": "What is this document about?"
  }'
```

**Response includes evaluation metrics:**
```json
{
  "answer": "The document discusses...",
  "interaction_id": 42,
  "evaluation_metrics": {
    "semantic_similarity": 0.85,
    "length_score": 0.92,
    "overall_score": 0.87
  }
}
```

### Submit Feedback

```bash
curl -X POST http://localhost:5000/feedback/42 \
  -H "Content-Type: application/json" \
  -d '{"rating": 5, "feedback": "Excellent answer!"}'
```

### View Analytics

```bash
curl http://localhost:5000/analytics/1
```

---

## 🧪 Development

### Running Tests

```bash
pytest tests/
```

### Code Structure

- **Models**: Data layer (SQLAlchemy ORM)
- **Services**: Business logic (document processing, AI, caching)
- **Routes**: API endpoints (blueprints)
- **Utils**: Helper functions and validators

### Adding New Features

1. **New Service**: Add to `src/services/`
2. **New Route**: Add to `src/routes/`
3. **New Model**: Add to `src/models/`
4. **Update Config**: Modify `src/config.py`

---

## 📊 API Reference

### Document Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main interface |
| `/upload` | POST | Upload single document |
| `/batch_upload` | POST | Upload multiple documents |
| `/delete/<doc_id>` | POST | Delete document |

### Q&A Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/qa/<doc_id>` | GET | Q&A interface |
| `/ask` | POST | Ask question (returns metrics) |

### Analytics Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/feedback/<id>` | POST | Submit feedback |
| `/analytics/<doc_id>` | GET | View analytics |

---

## 🔧 Configuration

### Environment Variables

```bash
# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b

# Flask
FLASK_ENV=development  # or production
DEBUG=True
SESSION_SECRET=your-secret-key

# Database
DATABASE_URL=sqlite:///instance/bharatqa.db

# File Upload
MAX_CONTENT_LENGTH=16777216  # 16MB
```

### Config Profiles

- `development`: Debug mode, verbose logging
- `production`: Optimized, minimal logging
- `testing`: In-memory database, test mode

---

## 📚 Documentation

- **[Quick Start Guide](docs/QUICK_START_GUIDE.md)** - Get started quickly
- **[Improvements](docs/IMPROVEMENTS.md)** - New features in v2.0
- **[Implementation Summary](docs/IMPLEMENTATION_SUMMARY.md)** - Technical details
- **[Ollama Setup](docs/OLLAMA_SETUP.md)** - Ollama configuration
- **[Deployment Guide](docs/LOCAL_DEPLOYMENT_GUIDE.md)** - Production deployment

---

## 🐛 Troubleshooting

### Ollama not connecting

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama
ollama serve
```

### DOCX files not processing

```bash
pip install python-docx
```

### Database errors

```bash
# Delete and recreate
rm instance/bharatqa.db
python run.py
```

### Import errors

```bash
# Ensure you're in the right directory
cd E:\NLP Project\BharatQA

# Reinstall dependencies
pip install -r requirements.txt
```

---

## 🚀 Deployment

### Production Setup

1. **Set environment to production:**
   ```bash
   export FLASK_ENV=production
   ```

2. **Use production database:**
   ```bash
   export DATABASE_URL=postgresql://user:pass@host/db
   ```

3. **Run with Gunicorn:**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 "src.app:create_app('production')"
   ```

### Docker Deployment

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "src.app:create_app('production')"]
```

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing`)
5. Open Pull Request

---

## 📝 License

MIT License - See LICENSE file for details

---

## 🙏 Acknowledgments

- **Ollama** - Local AI inference
- **ChromaDB** - Vector database
- **Flask** - Web framework
- **SQLAlchemy** - ORM

---

## 📧 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/BharatQA/issues)
- **Documentation**: [docs/](docs/)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/BharatQA/discussions)

---

**Version**: 2.0.0 (Restructured)  
**Status**: ✅ Production Ready  
**Last Updated**: 2025-10-31
