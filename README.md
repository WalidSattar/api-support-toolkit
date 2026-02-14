## api_health_check.py

A support-focused API troubleshooting script that prints status code, response time, and formatted output.

Examples:

```bash
python3 scripts/api_health_check.py https://api.github.com
python3 scripts/api_health_check.py https://api.github.com --show-headers
python3 scripts/api_health_check.py https://httpbin.org/post -X POST --json '{"hello":"world"}'
```
