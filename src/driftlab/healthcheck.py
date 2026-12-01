"""Authenticated readiness probe for a local server process; never follow redirects."""

import requests
from driftlab.config.settings import Settings


def main():
    settings = Settings.from_env()
    key = settings.api_key.get_secret_value() if settings.api_key else ""
    response = requests.get(
        "http://127.0.0.1:8000/api/readyz",
        headers={"Authorization": "Bearer " + key},
        timeout=(2, 4),
        allow_redirects=False,
    )
    if response.status_code != 200 or response.json().get("status") != "ready":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
