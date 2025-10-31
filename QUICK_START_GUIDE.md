# BharatQA v2.0 - Quick Start Guide

## 🚀 What's New in v2.0

This version adds 4 major improvements:
1. **Embedding Cache** - 10-100x faster repeated queries
2. **Multi-Format Support** - PDF, DOCX, TXT files
3. **Batch Upload** - Process multiple documents at once
4. **Quality Metrics** - Track answer quality automatically

---

## 📦 Installation

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

**New dependency**: `python-docx` for DOCX file support

### Step 2: Start Application
```bash
python app.py
```

The app will automatically create new database tables.

---

## 🎯 Using New Features

### 1. Embedding Cache (Automatic)

The cache works automatically - no configuration needed!

**How it works**:
- First query: Normal speed (~2-5 seconds)
- Same query again: **10-100x faster** (~0.1 seconds)

**Check cache stats** (in Python):
```python
from embedding_cache import EmbeddingCache
cache = EmbeddingCache()
print(cache.get_cache_stats())
```

### 2. Upload Different File Types

Now accepts:
- **PDF** files (`.pdf`)
- **DOCX** files (`.docx`)  
- **TXT** files (`.txt`)

Just use the normal upload interface - format is detected automatically.

### 3. Batch Upload Multiple Files

**Using curl**:
```bash
curl -X POST http://localhost:5000/batch_upload \
  -F "files[]=@document1.pdf" \
  -F "files[]=@document2.docx" \
  -F "files[]=@document3.txt"
```

**Using JavaScript**:
```javascript
const formData = new FormData();
formData.append('files[]', file1);
formData.append('files[]', file2);
formData.append('files[]', file3);

fetch('/batch_upload', {
    method: 'POST',
    body: formData
}).then(response => response.json())
  .then(data => console.log(data));
```

### 4. View Answer Quality Metrics

When you ask a question, the response now includes metrics:

**Request**:
```bash
curl -X POST http://localhost:5000/ask \
  -H "Content-Type: application/json" \
  -d '{"doc_id": 1, "question": "What is this document about?"}'
```

**Response** (now includes):
```json
{
  "answer": "The document is about...",
  "interaction_id": 42,
  "evaluation_metrics": {
    "semantic_similarity": 0.78,
    "length_score": 0.92,
    "overall_score": 0.83
  }
}
```

### 5. Submit User Feedback

Rate answers on a 1-5 scale:

```bash
curl -X POST http://localhost:5000/feedback/42 \
  -H "Content-Type: application/json" \
  -d '{"rating": 5, "feedback": "Excellent answer!"}'
```

### 6. View Document Analytics

See how well your documents are performing:

```bash
curl http://localhost:5000/analytics/1
```

**Returns**:
```json
{
  "document_id": 1,
  "document_name": "mydoc.pdf",
  "total_interactions": 25,
  "average_metrics": {
    "semantic_similarity": 0.82,
    "length_score": 0.89,
    "overall_score": 0.84
  },
  "user_satisfaction": {
    "average_rating": 4.3,
    "total_ratings": 15
  }
}
```

---

## 📋 Complete API Reference

### Document Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/upload` | POST | Upload single document (PDF/DOCX/TXT) |
| `/batch_upload` | POST | Upload multiple documents |
| `/delete/<doc_id>` | POST | Delete a document |

### Q&A Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/ask` | POST | Ask question (returns metrics) |
| `/qa/<doc_id>` | GET | Q&A interface for document |

### Analytics Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/feedback/<id>` | POST | Submit rating & feedback |
| `/analytics/<doc_id>` | GET | Get document analytics |

---

## 🧪 Testing Your Installation

### Test 1: Multi-Format Upload
1. Create test files: `test.pdf`, `test.docx`, `test.txt`
2. Upload each via the web interface
3. ✅ All should process successfully

### Test 2: Batch Upload
```bash
curl -X POST http://localhost:5000/batch_upload \
  -F "files[]=@test1.pdf" \
  -F "files[]=@test2.txt"
```
✅ Should return success for both files

### Test 3: Quality Metrics
1. Upload a document
2. Ask a question
3. Check response for `evaluation_metrics`
4. ✅ Should see scores between 0-1

### Test 4: Feedback
```bash
curl -X POST http://localhost:5000/feedback/1 \
  -H "Content-Type: application/json" \
  -d '{"rating": 5}'
```
✅ Should return success message

### Test 5: Cache Performance
1. Ask the same question twice
2. ✅ Second time should be much faster

---

## 🔧 Configuration

### Environment Variables

Create/edit `.env` file:

```bash
# Ollama settings
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b

# File upload limit (16MB default)
MAX_CONTENT_LENGTH=16777216
```

### Cache Settings

Default cache location: `./cache/embeddings/`

To change:
```python
from embedding_cache import EmbeddingCache
cache = EmbeddingCache(cache_dir="/custom/path")
```

---

## 🐛 Troubleshooting

### Issue: DOCX files not working
**Error**: `python-docx not installed`

**Solution**:
```bash
pip install python-docx
```

### Issue: Cache growing too large
**Solution**:
```python
from embedding_cache import EmbeddingCache
EmbeddingCache().clear()
```

### Issue: Metrics not appearing
**Solution**: Restart app to trigger database migration:
```bash
python app.py
```

### Issue: Ollama not connecting
**Solution**:
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama if needed
ollama serve
```

---

## 📊 Understanding Metrics

### Semantic Similarity (0-1)
- Measures how relevant the answer is
- Higher = better match to question & context
- **Good**: > 0.7

### Length Score (0-1)  
- Measures answer length appropriateness
- Too short or too long = lower score
- **Good**: > 0.8

### Overall Score (0-1)
- Combined quality metric
- Weighted average of all metrics
- **Good**: > 0.7

### User Rating (1-5)
- Direct user feedback
- **Good**: > 4.0

---

## 🎯 Best Practices

### For Best Performance
1. Keep Ollama running (`ollama serve`)
2. Let cache build up over time
3. Monitor cache size periodically

### For Best Quality
1. Encourage users to rate answers
2. Monitor analytics regularly
3. Check metrics for problem areas

### For Multiple Documents
1. Use batch upload for efficiency
2. Process similar documents together
3. Use meaningful filenames

---

## 📚 More Documentation

- **Full Features**: See `IMPROVEMENTS.md`
- **Implementation Details**: See `IMPLEMENTATION_SUMMARY.md`
- **System Overview**: See `README_OLLAMA.md`
- **Deployment**: See `LOCAL_DEPLOYMENT_GUIDE.md`

---

## 🆘 Getting Help

1. **Check logs**: Look at console output
2. **Verify Ollama**: `ollama list`
3. **Test database**: Check if `qa_interaction` table exists
4. **Review docs**: See documentation files above

---

## 🎉 You're Ready!

All improvements are now active. Start uploading documents and asking questions to see the new features in action!

**Key improvements**:
- ⚡ Faster (caching)
- 📄 More formats (PDF, DOCX, TXT)
- 📦 Batch processing
- 📊 Quality tracking

**Version**: 2.0.0  
**Status**: Production Ready ✅
