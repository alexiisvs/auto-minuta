from httpx import AsyncClient


async def test_get_app_config(client: AsyncClient) -> None:
    response = await client.get("/api/v1/config")

    assert response.status_code == 200
    body = response.json()
    assert body["whisper_model"] == "fake"
    assert body["whisper_device"] == "cpu"
