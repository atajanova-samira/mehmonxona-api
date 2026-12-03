import os
import pathlib

import psycopg
import pytest
from fastapi.testclient import TestClient

DSN = os.getenv("DATABASE_URL", "postgresql://mehmonxona:mehmonxona@localhost:5432/mehmonxona")


@pytest.fixture()
def mijoz():
    """Har bir test uchun toza baza: jadvallar qayta yaratiladi va namunaviy xonalar qo'shiladi."""
    sxema = (pathlib.Path(__file__).parent.parent / "sxema.sql").read_text()
    with psycopg.connect(DSN, autocommit=True) as c:
        c.execute("DROP TABLE IF EXISTS bandlovlar, xonalar")
        c.execute(sxema)
        c.execute("""INSERT INTO xonalar (nomi, guruh, tannarx, qoldiq) VALUES
            ('Standart 101', 'standart', 4500, 50),
            ('Lyuks 310', 'lyuks', 21000, 10),
            ('Oilaviy 402', 'standart', 16000, 2)""")
    from app.main import app

    return TestClient(app)
