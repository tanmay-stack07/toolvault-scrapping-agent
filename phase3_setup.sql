-- Phase 3 Setup: Classification & Storage
-- Run this in your Supabase SQL Editor

-- 1. Enable vector extension if not already enabled
create extension if not exists vector;

-- 2. Create the tool_metadata table
-- Note: 'nomic-embed-text-v1.5' usually outputs 768 dimensions.
-- If you are using OpenAI text-embedding-3-small, use 1536.
-- I am setting this to 768 based on the model choice. 
-- If you get a dimension error, change 768 to 1536.

CREATE TABLE IF NOT EXISTS tool_metadata (
    url_hash TEXT PRIMARY KEY REFERENCES raw_tools(url_hash),
    tool_name TEXT,
    category TEXT, -- AI Tools, No-Code, etc.
    access_type TEXT, -- Free, Paid, etc.
    summary TEXT,
    embedding VECTOR(768), -- Adjusted for nomic-embed-text-v1.5
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Create an index for faster similarity search
-- Uses HNSW index (IVFFlat is alternative)
CREATE INDEX ON tool_metadata USING hnsw (embedding vector_cosine_ops);
