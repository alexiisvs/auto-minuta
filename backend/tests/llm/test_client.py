import json

import httpx
import pytest
from pydantic import BaseModel

from src.llm.client import OllamaClient
from src.llm.config import LLMConfig
from src.llm.exceptions import LLMError, LLMModelNotFound, LLMUnavailable


class Answer(BaseModel):
    text: str


def _client(handler) -> OllamaClient:
    config = LLMConfig(_env_file=None, MODEL="modelo")
    return OllamaClient(config, transport=httpx.MockTransport(handler))


def _reply(content: str) -> httpx.Response:
    return httpx.Response(200, json={"message": {"content": content}, "done_reason": "stop"})


async def test_generate_asks_for_structured_output() -> None:
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/chat"
        requests.append(json.loads(request.content))
        return _reply('{"text": "hola"}')

    answer = await _client(handler).generate("sistema", "pregunta", Answer)

    assert answer == Answer(text="hola")
    assert requests[0]["model"] == "modelo"
    assert requests[0]["format"] == Answer.model_json_schema()
    assert requests[0]["think"] is False
    assert requests[0]["options"]["num_ctx"] == 8192


async def test_invalid_answer_is_retried_with_more_temperature() -> None:
    temperatures: list[float] = []

    def handler(request: httpx.Request) -> httpx.Response:
        temperatures.append(json.loads(request.content)["options"]["temperature"])
        return _reply('{"text": "cort' if len(temperatures) == 1 else '{"text": "completa"}')

    answer = await _client(handler).generate("", "", Answer)

    assert answer.text == "completa"
    assert temperatures[0] == 0 < temperatures[1]


async def test_fails_if_every_answer_is_invalid() -> None:
    with pytest.raises(LLMError, match="inválida"):
        await _client(lambda _: _reply("{}")).generate("", "", Answer)


@pytest.mark.parametrize(
    ("failure", "expected"),
    [
        (httpx.ConnectError("apagado"), LLMUnavailable),
        (httpx.ReadTimeout("lento"), LLMError),
        (httpx.Response(404, json={"error": "model not found"}), LLMModelNotFound),
        (httpx.Response(500, json={"error": "sin memoria"}), LLMError),
    ],
)
async def test_failures_become_app_errors(
    failure: Exception | httpx.Response, expected: type[LLMError]
) -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        if isinstance(failure, Exception):
            raise failure
        return failure

    with pytest.raises(LLMError) as error:
        await _client(handler).generate("", "", Answer)
    assert type(error.value) is expected
