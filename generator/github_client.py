"""GitHub REST and GraphQL API client with retries, disk caching, and rate-limit safety."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any

import requests


class GitHubClient:
    """Resilient GitHub API client supporting REST, GraphQL, retries, caching, and rate-limit safety."""

    def __init__(
        self,
        api_base: str = "https://api.github.com",
        graphql_url: str = "https://api.github.com/graphql",
        cache_dir: str | Path = ".cache/github",
        cache_ttl_seconds: int = 900,
        use_cache: bool = True,
        timeout: int = 12,
        max_retries: int = 2,
    ) -> None:
        self.api_base = api_base.rstrip("/")
        self.graphql_url = graphql_url
        self.cache_dir = Path(cache_dir)
        self.cache_ttl_seconds = cache_ttl_seconds
        self.use_cache = use_cache
        self.timeout = timeout
        self.max_retries = max_retries
        self.token = self._resolve_token()
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "User-Agent": "adithyen-cyber-terminal/2.0",
                "X-GitHub-Api-Version": "2022-11-28",
            }
        )
        if self.token:
            self.session.headers["Authorization"] = f"Bearer {self.token}"

        if self.use_cache:
            self.cache_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _resolve_token() -> str | None:
        for env_key in ("GITHUB_TOKEN", "GH_TOKEN"):
            val = os.environ.get(env_key, "").strip()
            if val:
                return val
        try:
            proc = subprocess.run(
                ["gh", "auth", "token"],
                capture_output=True,
                text=True,
                timeout=3,
                check=False,
            )
            if proc.returncode == 0:
                tok = proc.stdout.strip()
                if tok:
                    return tok
        except (OSError, subprocess.SubprocessError):
            pass
        return None

    @property
    def has_token(self) -> bool:
        return bool(self.token)

    def _cache_path(self, key: str) -> Path:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:24]
        return self.cache_dir / f"{digest}.json"

    def _read_cache(self, key: str) -> Any | None:
        if not self.use_cache:
            return None
        path = self._cache_path(key)
        if not path.exists():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            if time.time() - payload.get("cached_at", 0) <= self.cache_ttl_seconds:
                return payload.get("data")
        except (OSError, json.JSONDecodeError):
            return None
        return None

    def _write_cache(self, key: str, data: Any) -> None:
        if not self.use_cache:
            return
        path = self._cache_path(key)
        try:
            path.write_text(
                json.dumps({"cached_at": time.time(), "data": data}),
                encoding="utf-8",
            )
        except OSError:
            pass

    def _request_json(self, method: str, url: str, **kwargs: Any) -> Any | None:
        for attempt in range(self.max_retries + 1):
            try:
                resp = self.session.request(method, url, timeout=self.timeout, **kwargs)
            except requests.RequestException as exc:
                if attempt < self.max_retries:
                    time.sleep(0.8 * (attempt + 1))
                    continue
                print(f"[warn] Network error calling {url}: {exc}")
                return None

            remaining = resp.headers.get("X-RateLimit-Remaining")
            if remaining is not None and remaining.isdigit() and int(remaining) < 5:
                print(f"[warn] GitHub API rate limit nearly exhausted (remaining={remaining}).")

            if resp.status_code in (500, 502, 503, 504) and attempt < self.max_retries:
                time.sleep(0.8 * (attempt + 1))
                continue
            if resp.status_code in (403, 429):
                print(f"[warn] GitHub API rate limit/permission response ({resp.status_code}) for {url}")
                return None
            if resp.status_code == 404:
                return None
            if not resp.ok:
                print(f"[warn] GitHub API HTTP {resp.status_code} for {url}")
                return None

            try:
                return resp.json()
            except ValueError:
                return None
        return None

    def get_rest(self, path_or_url: str, params: dict[str, Any] | None = None) -> Any | None:
        url = (
            path_or_url
            if path_or_url.startswith("http")
            else f"{self.api_base}/{path_or_url.lstrip('/')}"
        )
        cache_key = f"GET:{url}:{json.dumps(params or {}, sort_keys=True)}"
        cached = self._read_cache(cache_key)
        if cached is not None:
            return cached
        data = self._request_json("GET", url, params=params)
        if data is not None:
            self._write_cache(cache_key, data)
        return data

    def post_graphql(self, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any] | None:
        if not self.has_token:
            return None
        cache_key = f"GQL:{query}:{json.dumps(variables or {}, sort_keys=True)}"
        cached = self._read_cache(cache_key)
        if cached is not None:
            return cached
        data = self._request_json(
            "POST",
            self.graphql_url,
            json={"query": query, "variables": variables or {}},
        )
        if not isinstance(data, dict):
            return None
        if data.get("errors"):
            msgs = "; ".join(err.get("message", "unknown") for err in data["errors"])
            print(f"[warn] GraphQL error: {msgs}")
            if not data.get("data"):
                return None
        self._write_cache(cache_key, data)
        return data

    def get_user(self, username: str) -> dict[str, Any] | None:
        data = self.get_rest(f"/users/{username}")
        return data if isinstance(data, dict) else None

    def get_repository(self, full_name: str) -> dict[str, Any] | None:
        data = self.get_rest(f"/repos/{full_name}")
        return data if isinstance(data, dict) else None

    def get_repo_languages(self, full_name: str) -> dict[str, int]:
        data = self.get_rest(f"/repos/{full_name}/languages")
        return data if isinstance(data, dict) else {}

    def get_public_events(self, username: str, per_page: int = 30) -> list[dict[str, Any]]:
        data = self.get_rest(
            f"/users/{username}/events/public",
            params={"per_page": min(max(per_page, 1), 100)},
        )
        return data if isinstance(data, list) else []

    def get_all_public_repositories(self, username: str) -> list[dict[str, Any]]:
        if self.has_token:
            gql_repos = self._fetch_repos_graphql(username)
            if gql_repos is not None:
                return gql_repos

        repos: list[dict[str, Any]] = []
        page = 1
        while page <= 5:
            batch = self.get_rest(
                f"/users/{username}/repos",
                params={"per_page": 100, "page": page, "sort": "updated", "type": "owner"},
            )
            if not isinstance(batch, list) or not batch:
                break
            for item in batch:
                if item.get("private"):
                    continue
                repos.append(
                    {
                        "name": item.get("name"),
                        "name_with_owner": item.get("full_name"),
                        "description": item.get("description"),
                        "url": item.get("html_url"),
                        "stars": int(item.get("stargazers_count") or 0),
                        "forks": int(item.get("forks_count") or 0),
                        "is_fork": bool(item.get("fork")),
                        "primary_language": item.get("language"),
                        "updated_at": item.get("updated_at"),
                        "pushed_at": item.get("pushed_at"),
                        "languages": None,
                    }
                )
            if len(batch) < 100:
                break
            page += 1
        return repos

    def _fetch_repos_graphql(self, username: str) -> list[dict[str, Any]] | None:
        query = """
        query($login: String!, $after: String) {
          user(login: $login) {
            repositories(
              first: 100,
              after: $after,
              privacy: PUBLIC,
              ownerAffiliations: OWNER,
              orderBy: {field: PUSHED_AT, direction: DESC}
            ) {
              pageInfo {
                hasNextPage
                endCursor
              }
              nodes {
                name
                nameWithOwner
                description
                url
                stargazerCount
                forkCount
                isFork
                updatedAt
                pushedAt
                primaryLanguage {
                  name
                }
                languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
                  edges {
                    size
                    node {
                      name
                    }
                  }
                }
              }
            }
          }
        }
        """
        collected: list[dict[str, Any]] = []
        cursor: str | None = None
        for _ in range(5):
            resp = self.post_graphql(query, {"login": username, "after": cursor})
            if not resp:
                return collected if collected else None
            repo_conn = ((resp.get("data") or {}).get("user") or {}).get("repositories")
            if not repo_conn:
                break
            for node in repo_conn.get("nodes") or []:
                lang_map: dict[str, int] = {}
                for edge in ((node.get("languages") or {}).get("edges") or []):
                    lang_name = ((edge.get("node") or {}).get("name") or "").strip()
                    size = int(edge.get("size") or 0)
                    if lang_name and size > 0:
                        lang_map[lang_name] = size
                primary = ((node.get("primaryLanguage") or {}).get("name")) or None
                collected.append(
                    {
                        "name": node.get("name"),
                        "name_with_owner": node.get("nameWithOwner"),
                        "description": node.get("description"),
                        "url": node.get("url"),
                        "stars": int(node.get("stargazerCount") or 0),
                        "forks": int(node.get("forkCount") or 0),
                        "is_fork": bool(node.get("isFork")),
                        "primary_language": primary,
                        "updated_at": node.get("updatedAt"),
                        "pushed_at": node.get("pushedAt"),
                        "languages": lang_map,
                    }
                )
            page_info = repo_conn.get("pageInfo") or {}
            if not page_info.get("hasNextPage"):
                break
            cursor = page_info.get("endCursor")
        return collected

    def get_contributions_graphql(self, username: str) -> dict[str, Any] | None:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              totalCommitContributions
              totalPullRequestContributions
              totalIssueContributions
              totalPullRequestReviewContributions
              restrictedContributionsCount
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    date
                    contributionCount
                    contributionLevel
                  }
                }
              }
            }
          }
        }
        """
        resp = self.post_graphql(query, {"login": username})
        if not resp:
            return None
        return ((resp.get("data") or {}).get("user") or {}).get("contributionsCollection")
