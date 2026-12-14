"""Docker HEALTHCHECK: exit 0 when GET /healthz on the local server returns 200.

The request uses the first host in DJANGO_ALLOWED_HOSTS as its Host header,
so the check passes even when only a public domain name is allowed.
"""

import os
import sys
import urllib.request


def main() -> int:
    first = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost").split(",")[0].strip()
    host = first.lstrip(".") if first and first != "*" else "localhost"
    port = os.environ.get("GUNICORN_BIND", "0.0.0.0:8000").rsplit(":", 1)[-1]
    request = urllib.request.Request(f"http://127.0.0.1:{port}/healthz", headers={"Host": host})
    try:
        with urllib.request.urlopen(request, timeout=4) as response:
            return 0 if response.status == 200 else 1
    except OSError:
        return 1


if __name__ == "__main__":
    sys.exit(main())
