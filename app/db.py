import atexit
from pgvector.psycopg import register_vector
from psycopg_pool import ConnectionPool

from app.config import settings

pool = ConnectionPool(
    settings.supabase_db_url.get_secret_value(),
    min_size=1,
    max_size=4,
    kwargs={"autocommit": True},
    configure=register_vector,
    check=ConnectionPool.check_connection,  # replaces dropped connections
    open=True,
)

atexit.register(pool.close)