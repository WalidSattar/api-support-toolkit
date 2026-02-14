#!/usr/bin/env python3
import argparse
import json
import sys
import time
from typing import Dict, Any, Optional

import requests


def parse_headers(header_list) -> Dict[str, str]:
    """
    Parse headers passed as: -H "Key: Value" -H "Other: Thing"
    """
    headers: Dict[str, str] = {}
    for h in header_list or []:
        if ":" not in h:
            raise ValueError(f"Invalid header format: '{h}'. Use 'Key: Value'")
        k, v = h.split(":", 1)
        headers[k.strip()] = v.strip()
    return headers


def pretty_json(text: str, limit: int = 3000) -> str:
    try:
        data = json.loads(text)
        out = json.dumps(data, indent=2)
        return out[:limit] + ("\n... (truncated)" if len(out) > limit else "")
    except Exception:
        return text[:limit] + ("\n... (truncated)" if len(text) > limit else "")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="API health check + troubleshooting helper (status, timing, headers, JSON pretty print)."
    )
    parser.add_argument("url", help="API URL to call (e.g., https://api.github.com)")
    parser.add_argument("-X", "--method", default="GET", help="HTTP method (GET, POST, PUT, DELETE, PATCH)")
    parser.add_argument("-t", "--timeout", type=int, default=10, help="Timeout seconds (default: 10)")
    parser.add_argument("-H", "--header", action="append", help='Add header (repeatable). Example: -H "Accept: application/json"')
    parser.add_argument("--token", help="Bearer token (adds Authorization: Bearer <token>)")
    parser.add_argument("--data", help="Raw request body (string)")
    parser.add_argument("--json", dest="json_body", help='JSON request body as string (e.g. \'{"a":1}\')')
    parser.add_argument("--show-headers", action="store_true", help="Print response headers")

    args = parser.parse_args()

    method = args.method.upper()
    headers = parse_headers(args.header)

    if args.token:
        headers["Authorization"] = f"Bearer {args.token}"

    body: Optional[Any] = None
    json_body: Optional[Any] = None

    if args.json_body:
        try:
            json_body = json.loads(args.json_body)
        except Exception as e:
            print(f"Invalid JSON passed to --json: {e}")
            return 2
    elif args.data:
        body = args.data

    print(f"\nChecking API: {args.url}")
    print(f"Method: {method}")
    print(f"Timeout: {args.timeout}s")
    if headers:
        print(f"Request Headers: {headers}")

    try:
        start = time.time()
        resp = requests.request(
            method,
            args.url,
            headers=headers or None,
            data=body,
            json=json_body,
            timeout=args.timeout,
        )
        elapsed = time.time() - start

        print(f"\nStatus Code: {resp.status_code}")
        print(f"Response Time: {elapsed:.2f} seconds")

        if args.show_headers:
            print("\nResponse Headers:")
            for k, v in resp.headers.items():
                print(f"{k}: {v}")

        content_type = resp.headers.get("Content-Type", "")
        print("\nResponse (formatted if JSON):")
        if "application/json" in content_type.lower():
            print(pretty_json(resp.text))
        else:
            # still try pretty JSON in case server lies about content-type
            print(pretty_json(resp.text))

        # Helpful hinting for common auth issues
        if resp.status_code in (401, 403):
            print("\nHint: 401/403 often means missing/invalid auth token or insufficient permissions.")

        return 0

    except requests.exceptions.Timeout:
        print("\nRequest failed: timed out. Hint: check network, DNS, or API latency; try increasing --timeout.")
        return 1
    except requests.exceptions.RequestException as e:
        print(f"\nRequest failed: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
