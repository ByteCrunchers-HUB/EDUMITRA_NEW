import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.db.seed import init_and_seed
from app.main import app


@pytest_asyncio.fixture(scope="session")
async def client():
    await init_and_seed()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
