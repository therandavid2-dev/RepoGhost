import argparse
import json
import re
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
import os


def repository(value):
    if '://' in value:
        url = urlparse(value)
        if url.scheme != 'https' or url.netloc.lower() != 'github.com':
            raise ValueError('Use an HTTPS GitHub repository URL.')
        value = url.path.strip('/')
    value = value.removesuffix('.git')
    if not re.fullmatch(r'[\w.-]+/[\w.-]+', value, flags=re.ASCII):
        raise ValueError('Expected owner/repository.')
    return value


def fetch(path):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'RepoGhost/0.1.0'}
    if os.getenv('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urlopen(Request('https://api.github.com/repos/' + path, headers=headers), timeout=20) as response:
        return json.load(response)


def analyze(meta, files, now=None):
    now = now or datetime.now(timezone.utc)
    days = (now - datetime.fromisoformat(meta['pushed_at'].replace('Z', '+00:00'))).days
    names = {f['name'].lower() for f in files}
    checks = {'recent_push': days <= 365, 'readme': any(n.startswith('readme') for n in names), 'license': bool(meta.get('license')) and meta['license'].get('spdx_id') not in (None, 'NOASSERTION'), 'not_archived': not meta.get('archived', False)}
    actions = {'recent_push': 'Review recent history and contact maintainers about project status.', 'readme': 'Add installation and usage documentation.', 'license': 'Clarify licensing with the rights holders before modifying or redistributing.', 'not_archived': 'Respect archived status; contact maintainers before proposing changes.'}
    return {'repository': meta['full_name'], 'days_since_push': days, 'stars': meta.get('stargazers_count', 0), 'open_issues_and_prs': meta.get('open_issues_count', 0), 'health_score': 25 * sum(checks.values()), 'checks': checks, 'dependency_files': sorted(names & {'requirements.txt','pyproject.toml','package.json','cargo.toml','go.mod','composer.json','gemfile','pom.xml'}), 'recovery_plan': [actions[k] for k,v in checks.items() if not v] + ['Inspect dependencies and run tests in an isolated environment before proposing changes.']}


def main():
    parser = argparse.ArgumentParser(description='Read-only GitHub repository health scanner')
    parser.add_argument('command', choices=['scan'])
    parser.add_argument('repository')
    args = parser.parse_args()
    try:
        repo = repository(args.repository)
        meta = fetch(repo)
        try:
            files = fetch(repo + '/contents')
        except HTTPError as exc:
            if exc.code != 404 or meta.get('size') != 0:
                raise
            files = []
        print(json.dumps(analyze(meta, files), indent=2))
    except (ValueError, HTTPError, URLError, TimeoutError) as exc:
        parser.exit(1, f'Scan failed: {exc}\n')


if __name__ == '__main__':
    main()
