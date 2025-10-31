"""Document management routes for BharatQA."""
import os
import uuid
import logging
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from werkzeug.utils import secure_filename
from src.models import db, Document, QAInteraction

# Create blueprints
documents_api_bp = Blueprint('documents_api', __name__, url_prefix='/api/documents')
documents_web_bp = Blueprint('documents_web', __name__)

def allowed_file(filename):
    """Check if file extension is allowed."""
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@documents_api_bp.route('/', methods=['GET'])
def list_documents():
    """Get list of all documents."""
    try:
        documents = Document.query.all()
        return jsonify([doc.to_dict() for doc in documents]), 200
    except Exception as e:
        logging.error(f"Error listing documents: {str(e)}")
        return jsonify({'error': 'Failed to list documents'}), 500

@documents_api_bp.route('/<int:doc_id>', methods=['GET'])
def get_document(doc_id):
    """Get specific document by ID."""
    try:
        document = Document.query.get_or_404(doc_id)
        return jsonify(document.to_dict()), 200
    except Exception as e:
        logging.error(f"Error getting document {doc_id}: {str(e)}")
        return jsonify({'error': 'Document not found'}), 404

@documents_api_bp.route('/', methods=['POST'])
def upload_document():
    """Upload and process a single document."""
    try:
        # Initialize services inside the function to avoid circular imports
        from src.services.document_service import DocumentService
        document_service = DocumentService()
        
        if 'file' not in request.files:
            return jsonify({'error': 'No file selected'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            from flask import current_app
            filename = secure_filename(file.filename) if file.filename else 'unnamed_file'
            # Add unique identifier to prevent conflicts
            unique_filename = f"{uuid.uuid4()}_{filename}"
            upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
            filepath = os.path.join(upload_folder, unique_filename)
            file.save(filepath)
            
            # Process document
            result = document_service.process_document(filepath, filename, unique_filename)
            
            if 'error' in result:
                # Clean up file if processing failed
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify(result), 400
            
            return jsonify(result), 201
        else:
            return jsonify({'error': 'Invalid file type. Please upload PDF, DOCX, or TXT files.'}), 400
            
    except Exception as e:
        logging.error(f"Error uploading document: {str(e)}")
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@documents_api_bp.route('/batch', methods=['POST'])
def batch_upload_documents():
    """Upload and process multiple documents."""
    try:
        # Initialize services inside the function to avoid circular imports
        from src.services.document_service import DocumentService
        document_service = DocumentService()
        
        # Support both 'files' and 'files[]' for compatibility
        if 'files' not in request.files and 'files[]' not in request.files:
            return jsonify({'error': 'No files selected'}), 400
        
        files = request.files.getlist('files') or request.files.getlist('files[]')
        results = []
        
        for file in files:
            if file and file.filename and allowed_file(file.filename):
                try:
                    from flask import current_app
                    filename = secure_filename(file.filename) if file.filename else 'unnamed_file'
                    unique_filename = f"{uuid.uuid4()}_{filename}"
                    upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
                    filepath = os.path.join(upload_folder, unique_filename)
                    file.save(filepath)
                    
                    # Process document
                    result = document_service.process_document(filepath, filename, unique_filename)
                    
                    if 'error' in result:
                        # Clean up file if processing failed
                        if os.path.exists(filepath):
                            os.remove(filepath)
                    
                    results.append(result)
                except Exception as e:
                    logging.error(f"Error processing {file.filename}: {str(e)}")
                    results.append({
                        'filename': file.filename if file.filename else 'unknown',
                        'status': 'error',
                        'message': str(e)
                    })
            else:
                results.append({
                    'filename': file.filename if file and file.filename else 'unknown',
                    'status': 'error',
                    'message': 'Invalid file type or no filename'
                })
        
        success_count = sum(1 for r in results if r.get('status') != 'error' and 'error' not in r)
        return jsonify({
            'results': results,
            'total': len(files),
            'success': success_count,
            'failed': len(files) - success_count
        }), 201
        
    except Exception as e:
        logging.error(f"Error batch uploading documents: {str(e)}")
        return jsonify({'error': f'Error processing files: {str(e)}'}), 500

@documents_api_bp.route('/<int:doc_id>', methods=['DELETE', 'POST'])
def delete_document(doc_id):
    """Delete a document and all associated data."""
    try:
        document = Document.query.get_or_404(doc_id)
        
        # Remove file
        from flask import current_app
        upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
        filepath = os.path.join(upload_folder, document.filepath)
        if os.path.exists(filepath):
            os.remove(filepath)
        
        # Remove from vector store
        from src.services.vector_service import VectorService
        vector_service = VectorService()
        vector_service.delete_document(doc_id)
        
        # Remove from database
        db.session.delete(document)
        db.session.commit()
        
        # Check if this is a web request (HTML form) or API request
        # HTML forms typically don't send Accept header with application/json
        is_web_request = request.method == 'POST' and (
            not request.is_json and 
            request.headers.get('Accept', '').find('application/json') == -1
        )
        
        if is_web_request:
            # Web request - redirect to index with flash message
            flash('Document deleted successfully', 'success')
            return redirect(url_for('documents_web.web_index'))
        
        # API request - return JSON
        return jsonify({'message': 'Document deleted successfully'}), 200
        
    except Exception as e:
        logging.error(f"Error deleting document {doc_id}: {str(e)}")
        # Check if this is a web request
        is_web_request = request.method == 'POST' and (
            not request.is_json and 
            request.headers.get('Accept', '').find('application/json') == -1
        )
        if is_web_request:
            flash(f'Error deleting document: {str(e)}', 'error')
            return redirect(url_for('documents_web.web_index'))
        return jsonify({'error': f'Error deleting document: {str(e)}'}), 500

# Web interface routes
@documents_web_bp.route('/', methods=['GET'])
def web_index():
    """Main web interface page."""
    documents = Document.query.all()
    return render_template('index.html', documents=documents)

@documents_web_bp.route('/documents', methods=['GET'])
def web_documents():
    """Web interface for documents."""
    documents = Document.query.all()
    return render_template('index.html', documents=documents)

@documents_web_bp.route('/upload', methods=['GET', 'POST'])
def web_upload():
    """Web interface for document upload."""
    if request.method == 'POST':
        # Initialize services inside the function to avoid circular imports
        from src.services.document_service import DocumentService
        document_service = DocumentService()
        
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            from flask import current_app
            filename = secure_filename(file.filename) if file.filename else 'unnamed_file'
            unique_filename = f"{uuid.uuid4()}_{filename}"
            upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
            filepath = os.path.join(upload_folder, unique_filename)
            file.save(filepath)
            
            try:
                # Process document
                result = document_service.process_document(filepath, filename, unique_filename)
                
                if 'error' in result:
                    flash(result['error'], 'error')
                    if os.path.exists(filepath):
                        os.remove(filepath)
                    return redirect(request.url)
                
                flash('File uploaded and processed successfully!', 'success')
                return redirect(url_for('documents_web.web_qa', doc_id=result['document_id']))
                
            except Exception as e:
                logging.error(f"Error processing file: {str(e)}")
                flash(f'Error processing file: {str(e)}', 'error')
                if os.path.exists(filepath):
                    os.remove(filepath)
                return redirect(request.url)
        else:
            flash('Invalid file type. Please upload PDF, DOCX, or TXT files.', 'error')
    
    return render_template('upload.html')

@documents_web_bp.route('/qa/<int:doc_id>')
def web_qa(doc_id):
    """Web interface for Q&A."""
    document = Document.query.get_or_404(doc_id)
    return render_template('qa.html', document=document)