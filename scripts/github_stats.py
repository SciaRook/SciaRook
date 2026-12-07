from __future__ import annotations

import datetime as dt
import json
import sys
import time

import requests

API = "https://api.github.com/graphql"


class GitHubError(RuntimeError):
    pass


class Client:
    def __init__(self, token: str, user: str):
        self.user = user
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
        })
        self.calls = 0

    def query(self, document: str, **variables):
        for attempt in range(5):
            response = self.session.post(
                API, json={"query": document, "variables": variables}, timeout=30
            )
            self.calls += 1
            if response.status_code in (502, 503, 504):
                time.sleep(2 ** attempt)
                continue
            if response.status_code == 403:
                # Secondary rate limit: back off and try again.
                time.sleep(10 * (attempt + 1))
                continue
            if response.status_code != 200:
                raise GitHubError(f"HTTP {response.status_code}: {response.text[:300]}")
            payload = response.json()
            if "errors" in payload:
                raise GitHubError(json.dumps(payload["errors"])[:300])
            return payload["data"]
        raise GitHubError("gave up after 5 attempts")

    def profile(self) -> dict:
        data = self.query(
            """
            query($login: String!) {
              user(login: $login) {
                id
                createdAt
                followers { totalCount }
                repositoriesContributedTo(
                  contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY]
                ) { totalCount }
              }
            }
            """,
            login=self.user,
        )
        return data["user"]

    def repositories(self) -> list[dict]:
        repos, cursor = [], None
        while True:
            data = self.query(
                """
                query($login: String!, $cursor: String) {
                  user(login: $login) {
                    repositories(
                      first: 100
                      after: $cursor
                      ownerAffiliations: OWNER
                      orderBy: { field: PUSHED_AT, direction: DESC }
                    ) {
                      pageInfo { hasNextPage endCursor }
                      nodes {
                        name
                        isFork
                        isPrivate
                        stargazerCount
                        defaultBranchRef { target { ... on Commit { oid } } }
                        languages(first: 8, orderBy: { field: SIZE, direction: DESC }) {
                          edges { size node { name } }
                        }
                      }
                    }
                  }
                }
                """,
                login=self.user,
                cursor=cursor,
            )
            page = data["user"]["repositories"]
            repos.extend(page["nodes"])
            if not page["pageInfo"]["hasNextPage"]:
                return repos
            cursor = page["pageInfo"]["endCursor"]

    def commit_total(self, created_at: str) -> int:
        start = dt.datetime.fromisoformat(created_at.replace("Z", "+00:00"))
        now = dt.datetime.now(dt.timezone.utc)
        total = 0
        year = start.year
        while year <= now.year:
            window_start = max(start, dt.datetime(year, 1, 1, tzinfo=dt.timezone.utc))
            window_end = min(now, dt.datetime(year, 12, 31, 23, 59, 59, tzinfo=dt.timezone.utc))
            data = self.query(
                """
                query($login: String!, $from: DateTime!, $to: DateTime!) {
                  user(login: $login) {
                    contributionsCollection(from: $from, to: $to) {
                      totalCommitContributions
                      restrictedContributionsCount
                    }
                  }
                }
                """,
                login=self.user,
                **{"from": window_start.isoformat(), "to": window_end.isoformat()},
            )
            bucket = data["user"]["contributionsCollection"]
            total += bucket["totalCommitContributions"]
            total += bucket["restrictedContributionsCount"]
            year += 1
        return total

    def repo_lines(self, repo: str, user_id: str, cursor: str | None = None) -> dict:
        added = deleted = commits = 0
        while True:
            data = self.query(
                """
                query($owner: String!, $name: String!, $id: ID!, $cursor: String) {
                  repository(owner: $owner, name: $name) {
                    defaultBranchRef {
                      target {
                        ... on Commit {
                          history(first: 100, author: { id: $id }, after: $cursor) {
                            pageInfo { hasNextPage endCursor }
                            nodes { additions deletions }
                          }
                        }
                      }
                    }
                  }
                }
                """,
                owner=self.user,
                name=repo,
                id=user_id,
                cursor=cursor,
            )
            branch = data["repository"]["defaultBranchRef"]
            if not branch:
                break
            history = branch["target"]["history"]
            for node in history["nodes"]:
                added += node["additions"]
                deleted += node["deletions"]
                commits += 1
            if not history["pageInfo"]["hasNextPage"]:
                break
            cursor = history["pageInfo"]["endCursor"]
        return {"additions": added, "deletions": deleted, "commits": commits}


def collect(token: str, user: str, count_forks: bool = False,
            include_private: bool = True) -> dict:
    client = Client(token, user)
    profile = client.profile()
    repos = client.repositories()
    owned = [r for r in repos if count_forks or not r["isFork"]]
    if not include_private:
        owned = [r for r in owned if not r["isPrivate"]]

    stars = sum(r["stargazerCount"] for r in owned)

    languages: dict[str, int] = {}
    for repo in owned:
        for edge in repo["languages"]["edges"]:
            languages[edge["node"]["name"]] = languages.get(edge["node"]["name"], 0) + edge["size"]

    added = deleted = 0
    for index, repo in enumerate(owned, 1):
        if not repo["defaultBranchRef"]:
            continue                      # empty repository
        print(f"  [{index}/{len(owned)}] counting lines", file=sys.stderr)
        counts = client.repo_lines(repo["name"], profile["id"])
        added += counts["additions"]
        deleted += counts["deletions"]

    return {
        "created_at": profile["createdAt"],
        "followers": profile["followers"]["totalCount"],
        "contributed": profile["repositoriesContributedTo"]["totalCount"],
        "repos": len(owned),
        "private_counted": include_private,
        "stars": stars,
        "commits": client.commit_total(profile["createdAt"]),
        "loc_added": added,
        "loc_deleted": deleted,
        "loc": added - deleted,
        "languages": sorted(languages.items(), key=lambda kv: -kv[1]),
        "api_calls": client.calls,
    }
