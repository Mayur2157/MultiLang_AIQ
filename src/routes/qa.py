"""Q&A routes for BharatQA."""
import logging
from flask import Blueprint, request, jsonify
from src.models import db, QAInteraction

# Create blueprint
qa_bp = Blueprint('qa', __name__, url_prefix='/api/qa')

@qa_bp.route('/ask', methods=['POST'])
def ask_question():
    """Ask a question about a document."""
    try:
        # Initialize services inside the function to avoid circular imports
        from src.services.ai_service import AIService
        from src.services.vector_service import VectorService
        from src.services.language_service import LanguageService
        from src.services.evaluation_service import EvaluationService
        
        ai_service = AIService()
        vector_service = VectorService()
        language_service = LanguageService()
        evaluation_service = EvaluationService()
        
        data = request.get_json()
        question = data.get('question', '').strip()
        doc_id = data.get('doc_id')
        
        if not question:
            return jsonify({'error': 'Question is required'}), 400
        
        if not doc_id:
            return jsonify({'error': 'Document ID is required'}), 400
        
        # Import Document model here to avoid circular imports
        from src.models.document import Document
        document = Document.query.get(doc_id)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        # Detect question language
        question_language = language_service.detect_language(question)
        
        # Retrieve relevant context from vector store
        # Use larger top_k for better cross-lingual retrieval
        context_chunks = vector_service.search_similar_chunks(doc_id, question, top_k=5)
        context = ' '.join(context_chunks) if context_chunks else ''
        
        # Log context availability for debugging
        if not context or len(context.strip()) < 50:
            logging.warning(f"Limited context found for question in {question_language}: {len(context)} chars")
        
        # Generate answer using AI service
        answer = ai_service.answer_question(question, context, question_language)
        
        # Evaluate answer quality
        evaluation = evaluation_service.evaluate_answer(question, answer, context)
        
        # Store Q&A interaction with metrics
        qa_interaction = QAInteraction(
            document_id=doc_id,
            question=question,
            answer=answer,
            context_used=context[:500] if context else None,
            semantic_similarity=evaluation.get('semantic_similarity'),
            length_score=evaluation.get('length_score'),
            overall_score=evaluation.get('overall_score')
        )
        db.session.add(qa_interaction)
        db.session.commit()
        
        return jsonify({
            'answer': answer,
            'question_language': question_language,
            'document_language': document.language,
            'interaction_id': qa_interaction.id,
            'evaluation_metrics': evaluation
        }), 200
        
    except Exception as e:
        logging.error(f"Error answering question: {str(e)}")
        return jsonify({'error': f'Error processing question: {str(e)}'}), 500

@qa_bp.route('/feedback/<int:interaction_id>', methods=['POST'])
def submit_feedback(interaction_id):
    """Submit user feedback for a Q&A interaction."""
    try:
        data = request.get_json()
        rating = data.get('rating')
        feedback = data.get('feedback', '').strip()
        
        interaction = QAInteraction.query.get_or_404(interaction_id)
        
        if rating is not None:
            if not (1 <= rating <= 5):
                return jsonify({'error': 'Rating must be between 1 and 5'}), 400
            interaction.user_rating = rating
        
        if feedback:
            interaction.user_feedback = feedback
        
        db.session.commit()
        
        return jsonify({
            'message': 'Feedback submitted successfully',
            'interaction': interaction.to_dict()
        }), 200
        
    except Exception as e:
        logging.error(f"Error submitting feedback: {str(e)}")
        return jsonify({'error': f'Error submitting feedback: {str(e)}'}), 500