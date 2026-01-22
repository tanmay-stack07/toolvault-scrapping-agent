-- The tool_metadata table was created with vector(1536) but Nomic Embed v1.5 outputs 768 dimensions.
-- Please run this in the Supabase SQL Editor to fix it.

ALTER TABLE tool_metadata DROP COLUMN IF EXISTS embedding;
ALTER TABLE tool_metadata ADD COLUMN embedding vector(768);
create index on tool_metadata using hnsw (embedding vector_cosine_ops);
