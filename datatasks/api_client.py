import json
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class ApiError(Exception):
    pass


class ApiClient:
    """Fetches JSON from a URL. A local file path also works, for offline runs."""

    def __init__(self, timeout=10, retries=3):
        self.timeout = timeout
        self.session = requests.Session()
        retry = Retry(total=retries, backoff_factor=0.5,
                      status_forcelist=(429, 500, 502, 503, 504))
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def get_json(self, source, params=None):
        try:
            if source.startswith(("http://", "https://")):
                resp = self.session.get(source, params=params, timeout=self.timeout)
                resp.raise_for_status()
                return resp.json()
            return json.loads(Path(source).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            # requests errors are OSError, bad JSON is ValueError
            raise ApiError(f"could not load {source}: {e}") from e
