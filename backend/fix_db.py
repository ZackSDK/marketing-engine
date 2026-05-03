from sqlalchemy import text
from core.database import engine

with engine.connect() as conn:
    try:
        conn.execute(text('ALTER TABLE briefs ADD COLUMN user_id INTEGER;'))
        conn.commit()
        print('Column user_id added!')
    except Exception as e:
        print('Error:', e)
