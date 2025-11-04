-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create qa_pairs table
CREATE TABLE IF NOT EXISTS qa_pairs (
    id SERIAL PRIMARY KEY,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    embedding vector(384),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Create index on embedding column for cosine similarity search
CREATE INDEX IF NOT EXISTS qa_pairs_embedding_idx ON qa_pairs 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger to automatically update updated_at
CREATE TRIGGER update_qa_pairs_updated_at BEFORE UPDATE ON qa_pairs
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

