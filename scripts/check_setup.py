import psycopg
from google import genai
from google.genai import types

from app.config import settings

client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())
res = client.models.embed_content(
    model=settings.embed_model,
    contents="task: question answering | query: What is RAM?",
    config=types.EmbedContentConfig(output_dimensionality=settings.embed_dim),
)
print("Embedding dim:", len(res.embeddings[0].values))

with psycopg.connect(settings.supabase_db_url.get_secret_value()) as conn:
    n = conn.execute("select count(*) from chunks where strategy = %s", (settings.strategy,)).fetchone()[0]
print("Chunks:", n)
