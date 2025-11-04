# Smart Company Discovery Assistant

An AI-powered Q&A knowledge base system that helps answer customer questions using semantic search and LLM completions.

## Architecture

- **FastAPI**: Main web app with UI for managing Q&A pairs
- **Flask**: AI service that generates embeddings and LLM answers
- **PostgreSQL + pgvector**: Database with vector similarity search

## Quick Start

### Docker (Recommended)

1. Copy `.env.example` to `.env` and add your OpenRouter API key (optional - only needed for LLM answers)

2. Start everything:
   ```bash
   docker-compose up -d
   ```

3. Add some example data:
   ```bash
   python scripts/seed_example_data.py
   ```

4. Open http://localhost:8080

That's it! The system will automatically:
- Set up the database with pgvector
- Run migrations
- Generate embeddings for Q&A pairs as you add them

### Manual Setup

1. **Database**: Install PostgreSQL with pgvector extension, create a database, and run `migrations/001_init.sql`

2. **FastAPI**: Install dependencies with `pip install -r requirements.txt` and run `uvicorn app.main:app`

3. **Flask**: Install dependencies in `flask-service/` and run `python app.py`

4. Set environment variables in `.env` (see `.env.example`)

## How It Works

When you ask a question:
1. The system generates an embedding for your question
2. It finds the 3 most similar Q&A pairs using vector similarity
3. It uses those as context to generate an answer via OpenRouter's LLM

Embeddings are generated automatically when you add Q&A pairs. They use a free local model (`all-MiniLM-L6-v2`), so no API costs.

## Key Features

- **Semantic search**: Find similar questions even if wording differs
- **AI answers**: Generate context-aware answers from your knowledge base
- **CRUD operations**: Full create, read, update, delete for Q&A pairs
- **Search & filter**: Find Q&A pairs by keyword

## API Endpoints

- `GET /ask` - Ask questions page
- `GET /qa` - Manage Q&A pairs
- `POST /api/ask` - Submit a question (JSON API)
- Full REST API at `/docs` (Swagger UI)

## Troubleshooting

**Embeddings not working?** 
- First run downloads the model (~90MB) - give it a minute
- Check Flask logs: `docker-compose logs flask-service`
- If you added Q&A pairs before embeddings were ready, run: `docker-compose exec fastapi-service python3 /tmp/generate_embeddings.py`

**Database connection issues?**
- Verify PostgreSQL is running and `DATABASE_URL` is correct
- Ensure pgvector extension is enabled: `CREATE EXTENSION vector;`

**Docker issues?**
- Check logs: `docker-compose logs [service-name]`
- Verify ports 5432, 5000, 8080 are available

## Environment Variables

- `DATABASE_URL` - PostgreSQL connection string
- `FLASK_SERVICE_URL` - Flask service URL (default: http://localhost:5000)
- `OPENROUTER_API_KEY` - Optional, only needed for LLM answers
- `PORT` - FastAPI port (default: 8080)

## Project Structure

```
app/              # FastAPI application
flask-service/    # AI service (embeddings + LLM)
web/              # Templates and static files
migrations/       # Database migrations
scripts/          # Utility scripts
```

## Notes

- The OpenRouter API key is optional. Without it, embedding generation still works, but LLM answer generation won't.
- Embeddings use a free local model, so there are no API costs for that part.
- The system automatically generates embeddings when you create Q&A pairs.
