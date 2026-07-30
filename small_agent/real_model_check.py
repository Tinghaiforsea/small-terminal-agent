from __future__ import annotations

from dataclasses import dataclass
import json
from urllib import request
from urllib.error import HTTPError, URLError


@dataclass
class EndpointDiagnosis:
    ok: bool
    message: str
    models: list[str]


class UrllibHTTP:
    def get_json(self, url: str) -> dict:
        with request.urlopen(url, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))


def diagnose_model_endpoint(base_url: str, model: str, http: UrllibHTTP | None = None) -> EndpointDiagnosis:
    http = http or UrllibHTTP()
    endpoint = f"{base_url.rstrip('/')}/models"
    try:
        payload = http.get_json(endpoint)
    except (URLError, ConnectionError, TimeoutError) as exc:
        return EndpointDiagnosis(
            ok=False,
            message=(
                "No model service is reachable at "
                f"{endpoint}. Start Ollama or LM Studio first. Detail: {exc}"
            ),
            models=[],
        )
    except HTTPError as exc:
        return EndpointDiagnosis(
            ok=False,
            message=f"The endpoint responded with HTTP {exc.code}. Check base_url and API configuration.",
            models=[],
        )

    models = [item.get("id", "") for item in payload.get("data", []) if item.get("id")]
    if model in models:
        return EndpointDiagnosis(True, f"Model endpoint is ready and {model} is available.", models)
    return EndpointDiagnosis(
        ok=False,
        message=f"The endpoint is reachable, but {model} is not listed. Available models: {models}",
        models=models,
    )

