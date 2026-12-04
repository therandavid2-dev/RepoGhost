# RepoGhost 👻

**Dead repositories deserve a second life.**

A read-only GitHub repository health scanner. Python 3.10+, no external dependencies.

## Quick start

```sh
git clone https://github.com/therandavid2-dev/RepoGhost.git
cd RepoGhost
python repoghost.py scan owner/repository
```

You can also supply a full HTTPS GitHub repository URL. Optionally set `GITHUB_TOKEN` in your environment for authenticated API requests. Never commit tokens. Public anonymous requests are subject to GitHub rate limits.

The JSON report includes days since last push, root-level dependency manifests, README, license metadata, archived status, and suggested recovery steps. The health score is a simple heuristic (25 points per check), not a validated quality measure. Inactivity does not prove abandonment. Open issue counts include pull requests. No repository code is executed or modified. Dependency versions and test failures are not analyzed yet.

## Tests

```sh
python -m unittest discover -s tests -v
```

## Roadmap

- Dependency version analysis and isolated testing
- Optional AI-assisted recovery plans
- Dashboard and human-reviewed patch proposals

Respect repository licenses and maintainer preferences. Do not submit unsolicited automated pull requests.

## License

MIT. See [LICENSE](LICENSE).
