from sqlalchemy import text
from core.database import engine

with engine.connect() as conn:
    try:
        conn.execute(text('ALTER TABLE briefs ADD COLUMN full_strategy JSONB;'))
        conn.commit()
        print('Column full_strategy added!')
    except Exception as e:
        print('Error:', e)