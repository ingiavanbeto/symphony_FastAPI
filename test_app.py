import pytest
from httpx import AsyncClient
import asyncio

from prueba_docker import app  # la app FastAPI definida en el repo


@pytest.mark.asyncio
async def test_get_data_sin_datos():
    # Con la app recién iniciada no habrá datos TCP => status no_data
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.get("/data")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] in {"ok", "no_data"}
