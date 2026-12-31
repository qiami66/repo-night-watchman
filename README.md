# Repo Night Watchman

A Sprite agent + GitHub connector that turns repo chaos into one morning page — CI failures in red, stale PRs in yellow, new issues in blue. Read-only, SQLite dedup, static HTML. No API keys or secrets live in the Sprite or this repo; the GitHub credential stays with the connector, off the Sprite.

## How it works

1. A Fly.io Sprite runs the agent; the GitHub Sprites connector feeds recent issues, PRs and CI runs as JSON at deploy/run time.
2. `watchman.py` classifies each item: CI failure or suspected bug/security → red, stale PR / awaiting review → yellow, new issue → blue.
3. Items are deduplicated by SHA-256 hash in a local SQLite database, so re-runs only surface fresh items.
4. The result is rendered as a single static HTML morning page. The tool is read-only: it never writes to the repository.

## Run

```bash
python3 watchman.py sample-items.json watchman.db
```

The first line of output is the counts; the second is the static HTML morning page. Re-running with the same `watchman.db` reports `fresh=0/4` because every item was already seen.

## Status / sample run

Sprite + GitHub connector authorization is pending the owner's confirmation of the connector's broad OAuth scopes (`repo` + `read:org` — read/write access to all public and private repositories, with no read-only or single-repo option), so a real-data run on a Sprite has not been completed yet. The counts below are from the clearly-labelled local sample in `sample-items.json`, not live GitHub data:

```
fresh=4/4 red=1 yellow=2 blue=1
```

Re-running against the same SQLite database gives `fresh=0/4 red=0 yellow=0 blue=0`, confirming dedup.

## Hack-mas

Built for Fly.io Hack-mas 2026 (https://fly.io/hackmas/) — a Sprite agent that watches your repo overnight and hands you one calm page in the morning.
