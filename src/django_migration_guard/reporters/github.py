"""Post the findings as one pull request comment, updated on every run."""

import json
import os
import urllib.error
import urllib.request

MARKER = "<!-- django-migration-guard -->"


def _cell(text):
    return text.replace("\\", "\\\\").replace("|", "\\|").replace("`", "'").replace("\n", " ")


def build_comment(findings, checked, unmatched):
    lines = [MARKER, "### django-migration-guard", ""]
    if findings:
        lines += ["| Rule | Severity | Location | Problem | Safer approach |", "|-|-|-|-|-|"]
        for f in findings:
            location = f"{f.path}:{f.line}" if f.line else f.path
            lines.append(
                f"| {f.rule_id} | {f.severity.name.lower()} | `{_cell(location)}` "
                f"| {_cell(f.message)} | {_cell(f.safer)} |"
            )
    else:
        lines.append(f"No findings in {checked} migration(s).")
    if unmatched:
        lines += ["", "Not checked, no installed app loads them:"]
        lines += [f"- `{_cell(name)}`" for name in unmatched]
    return "\n".join(lines)


def _request(method, url, token, payload=None):
    request = urllib.request.Request(
        url,
        method=method,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "django-migration-guard",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def _find_comment(url, token):
    page = 1
    while True:
        comments = _request("GET", f"{url}?per_page=100&page={page}", token)
        for comment in comments:
            # Only edit a bot's comment, never a person's that quotes the marker.
            if comment["user"]["type"] == "Bot" and comment["body"].startswith(MARKER):
                return comment
        if len(comments) < 100:
            return None
        page += 1


def post_comment(findings, checked, unmatched, env=os.environ):
    """Create or update the comment. A failure is reported but never changes the result."""
    token = env.get("GITHUB_TOKEN")
    repository = env.get("GITHUB_REPOSITORY")
    event_path = env.get("GITHUB_EVENT_PATH")
    if not (token and repository and event_path):
        print("No GitHub pull request context; skipping the comment.")
        return
    try:
        with open(event_path, encoding="utf-8") as handle:
            number = json.load(handle).get("pull_request", {}).get("number")
        if not number:
            print("Not a pull request; skipping the comment.")
            return
        api = f"{env.get('GITHUB_API_URL', 'https://api.github.com')}/repos/{repository}"
        url = f"{api}/issues/{number}/comments"
        existing = _find_comment(url, token)
        payload = {"body": build_comment(findings, checked, unmatched)}
        if existing:
            _request("PATCH", f"{api}/issues/comments/{existing['id']}", token, payload)
        elif findings or unmatched:
            _request("POST", url, token, payload)
    except (OSError, ValueError, KeyError, urllib.error.URLError) as exc:
        print(f"Could not post the pull request comment (expected on forks): {exc}")
