"""Tiny GitHub API client: stdlib only, token from env, rate-limit aware."""
import json, os, time, urllib.error, urllib.request

API = "https://api.github.com"


class ApiError(Exception):
    pass


def _token():
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")


def request(path, body=None, retries=3):
    url = path if path.startswith("http") else API + path
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "mission-terminal-profile",
               "X-GitHub-Api-Version": "2022-11-28"}
    if _token():
        headers["Authorization"] = f"Bearer {_token()}"
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=data, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            remaining, reset = e.headers.get("x-ratelimit-remaining"), e.headers.get("x-ratelimit-reset")
            retry_after = e.headers.get("retry-after")
            limited = e.code in (403, 429) and (remaining == "0" or retry_after)
            if limited:
                wait = int(retry_after) if retry_after else max(0, int(reset or 0) - int(time.time())) + 1
                if wait <= 90 and attempt < retries:
                    print(f"rate limited, waiting {wait}s")
                    time.sleep(wait)
                    continue
                raise ApiError(f"rate limited (retry in {wait}s)")
            if e.code >= 500 and attempt < retries:
                time.sleep(2 ** attempt * 2)
                continue
            raise ApiError(f"HTTP {e.code} for {url}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < retries:
                time.sleep(2 ** attempt * 2)
                continue
            raise ApiError(f"network error for {url}: {e}")


def graphql(query, variables=None):
    out = request("/graphql", {"query": query, "variables": variables or {}})
    if out.get("errors"):
        raise ApiError("GraphQL: " + "; ".join(e.get("message", "?") for e in out["errors"]))
    return out["data"]
