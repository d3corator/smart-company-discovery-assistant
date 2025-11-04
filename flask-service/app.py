import os
import json
import sys
import traceback
from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
from services.openrouter import OpenRouterService
import logging

# Configure logging to stdout/stderr for Docker
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/company_discovery?sslmode=disable")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")

# OpenRouter API key is optional - only needed for LLM completions
# Embeddings use free local models (sentence-transformers)
if not OPENROUTER_API_KEY:
    logger.warning("OPENROUTER_API_KEY not set. LLM completions will fail, but embeddings will work.")

logger.info("Initializing OpenRouterService...")
openrouter = OpenRouterService(OPENROUTER_API_KEY if OPENROUTER_API_KEY else "dummy")
logger.info("OpenRouterService initialized")

def get_db_connection():
    """Get PostgreSQL database connection."""
    return psycopg2.connect(DATABASE_URL)

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"}), 200

@app.route('/health/detailed', methods=['GET'])
def health_detailed():
    """Detailed health check including embedding model status."""
    embedding_status = {
        "available": openrouter.embedding_model is not None,
        "model_name": "all-MiniLM-L6-v2" if openrouter.embedding_model else None
    }
    
    if openrouter.embedding_model:
        try:
            # Test embedding generation
            test_embedding = openrouter.generate_embedding("test")
            embedding_status["test_successful"] = test_embedding is not None
            embedding_status["embedding_dimension"] = len(test_embedding) if test_embedding else None
        except Exception as e:
            embedding_status["test_successful"] = False
            embedding_status["test_error"] = str(e)
    
    return jsonify({
        "status": "ok",
        "embedding_model": embedding_status,
        "openrouter_api_key_set": bool(OPENROUTER_API_KEY and OPENROUTER_API_KEY != "")
    }), 200

@app.route('/generate-embedding', methods=['POST'])
def generate_embedding():
    """
    Generate and store embedding for a Q&A pair.
    """
    try:
        data = request.get_json()
        if not data or 'id' not in data or 'question' not in data:
            return jsonify({"error": "id and question are required", "status": 400}), 400
        
        qa_id = data['id']
        question = data['question'].strip()
        
        if not question:
            return jsonify({"error": "Question cannot be empty", "status": 400}), 400
        
        # Generate embedding for the question
        logger.info(f"Generating embedding for question ID {qa_id}: {question[:50]}...")
        embedding = openrouter.generate_embedding(question)
        if not embedding:
            error_msg = "Failed to generate embedding. Check logs for details."
            logger.error(f"Failed to generate embedding for question ID {qa_id}. Embedding model may not be loaded.")
            return jsonify({"error": error_msg, "status": 500}), 500
        
        logger.info(f"Successfully generated embedding (length: {len(embedding)}) for question ID {qa_id}")
        
        # Store embedding in database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        embedding_str = '[' + ','.join(map(str, embedding)) + ']'
        
        query = "UPDATE qa_pairs SET embedding = %s::vector WHERE id = %s"
        cursor.execute(query, (embedding_str, qa_id))
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            "message": "Embedding generated and stored successfully",
            "status": 200
        }), 200
        
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"Error in generate_embedding: {str(e)}\n{error_trace}")
        return jsonify({
            "error": f"Internal server error: {str(e)}",
            "status": 500
        }), 500

@app.route('/generate-answer', methods=['POST'])
def generate_answer():
    """
    Generate answer based on question using vector similarity search.
    """
    try:
        data = request.get_json()
        if not data or 'question' not in data:
            return jsonify({"error": "Question is required", "status": 400}), 400
        
        question = data['question'].strip()
        if not question:
            return jsonify({"error": "Question cannot be empty", "status": 400}), 400
        
        # Generate embedding for the question
        logger.info(f"Generating embedding for user question: {question[:50]}...")
        question_embedding = openrouter.generate_embedding(question)
        if not question_embedding:
            error_msg = "Failed to generate embedding. Check logs for details."
            logger.error(f"Failed to generate embedding for user question. Embedding model may not be loaded.")
            return jsonify({"error": error_msg, "status": 500}), 500
        
        logger.info(f"Successfully generated embedding (length: {len(question_embedding)}) for user question")
        
        # Find top 3 most similar Q&A pairs using vector similarity
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Use cosine similarity to find top 3 matches
        # Convert embedding list to PostgreSQL vector format string
        embedding_str = '[' + ','.join(map(str, question_embedding)) + ']'
        
        query = """
            SELECT id, question, answer
            FROM qa_pairs
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector
            LIMIT 3
        """
        
        cursor.execute(query, (embedding_str,))
        similar_pairs = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # If no similar pairs found, return a default message
        if not similar_pairs:
            answer = "I don't have enough information in my knowledge base to answer this question. Please add relevant Q&A pairs to the knowledge base."
        else:
            # Construct context from similar Q&A pairs
            context = "\n".join([
                f"Q: {pair['question']}\nA: {pair['answer']}"
                for pair in similar_pairs
            ])
            
            # Build prompt
            prompt = f"""Based on the following Q&A pairs from our knowledge base, please answer the user's question.

{context}

User's question: {question}

Please provide a helpful answer based on the knowledge base above. If the question cannot be fully answered with the provided context, say so clearly."""
            
            # Generate answer using LLM
            answer = openrouter.generate_completion(prompt)
            
            if not answer:
                # Fallback if LLM fails
                answer = f"Based on our knowledge base, here's what I found:\n\n" + "\n\n".join([
                    f"Q: {pair['question']}\nA: {pair['answer']}"
                    for pair in similar_pairs[:1]
                ])
        
        return jsonify({
            "answer": answer,
            "status": 200
        }), 200
        
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"Error in generate_answer: {str(e)}\n{error_trace}")
        return jsonify({
            "error": f"Internal server error: {str(e)}",
            "status": 500
        }), 500

if __name__ == '__main__':
    port = int(os.getenv("FLASK_PORT", "5000"))
    logger.info(f"Starting Flask application on port {port}")
    logger.info(f"Database URL: {DATABASE_URL[:30]}...")
    app.run(host='0.0.0.0', port=port, debug=False)

