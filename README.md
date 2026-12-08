# Agent Commerce Readiness Check

A GitHub Action that scores an online store's readiness for AI shopping agents, with the open-source
[acr-scanner](https://github.com/aithos-ecommerce/acr-scanner) engine behind
[Agent Commerce Ratings](https://agentcommerceratings.com/).

It reads the store's public pages the way an agent would and checks 25 signals in four pillars (scoring grid v2):

- **Protocols** (40): UCP profile, agent checkout, payment handlers, MCP endpoint, A2A agent card, ACP, signed
  agent identity.
- **Documentation** (20): llms.txt, llms-full.txt, agents.md, WebMCP, robots.txt and its rules for AI agents.
- **Product data** (20): Product structured data, price, availability, identifier, shipping and returns.
- **Access** (20): the homepage answers, AI user agents (GPTBot, ChatGPT-User, ClaudeBot, Claude-User,
  Perplexity-User) get the pages, and robots.txt lets AI crawlers in.

## Independent, open, verifiable

Agent Commerce Ratings aims to be a neutral yardstick for agentic commerce: one public grid, applied the same way
to every store on every platform, so merchants, platform teams and spec authors can see where things stand and
what to fix. That claim is meant to be checked, not believed:

- **Not run by a platform or a protocol author.** Agent Commerce Ratings is not run by any of the commerce
  platforms it rates or by the authors of the protocols it measures. It is published by Aithos (Innoestate
  Holdings), which also sells services and badge apps to online merchants: that is why everything below is public.
- **One public grid.** The checks, their points and the grade thresholds are data in
  [`methodology/v2.json`](https://github.com/aithos-ecommerce/acr-scanner/blob/main/src/acr_scanner/methodology/v2.json),
  versioned and under CC BY 4.0. The same grid scores every store, whatever its platform.
- **Nothing else enters the score.** The score is a pure function of the public evidence and the grid. This
  Action keeps the evidence (`report` output); anyone can rerun the open-source engine and get the same result.
- **Open to challenge.** A check you think is wrong can be
  [disputed in public](https://github.com/aithos-ecommerce/acr-scanner/issues/new?template=score-dispute.yml).
- **One tool among others.** Other scanners exist, some run by platforms or vendors; the engine's README
  [lists them](https://github.com/aithos-ecommerce/acr-scanner#other-tools).

## When to use it

Use it to catch a regression before it ships: a theme update that drops the Product JSON-LD, a robots.txt that
starts blocking AI agents, an `llms.txt` that disappears.

## Usage

```yaml
name: agent-readiness
on:
  schedule:
    - cron: "17 6 * * 1"   # every Monday
  workflow_dispatch:

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: aithos-ecommerce/agent-readiness-check@v1
        with:
          domain: example-store.com
          min-grade: B
```

On a preview deployment:

```yaml
      - uses: aithos-ecommerce/agent-readiness-check@v1
        with:
          domain: ${{ steps.deploy.outputs.preview-host }}
          min-score: 70
          product-url: https://${{ steps.deploy.outputs.preview-host }}/products/sample
```

The job summary shows the score, the points per pillar and every check not passed, with what it measures.

### Inputs

| Input | Default | |
|---|---|---|
| `domain` | (required) | Domain or URL of the store, a port is allowed (`staging.example.com:8443`). |
| `min-score` | `0` | Fail below this score (0 never fails). |
| `min-grade` | empty | Fail below this grade: `A` (≥ 80), `B` (≥ 60), `C` (≥ 40), `D` (≥ 20), `E`. |
| `product-url` | empty | A product page to read when the scanner cannot find one on its own. |
| `fail-on-incomplete` | `false` | Fail when some checks could not be measured (timeouts, rate limits). Otherwise a warning. |
| `scanner-version` | latest | acr-scanner version from PyPI. |

### Outputs

`score`, `grade`, `complete` (`true` when every check was measured) and `report` (path of the JSON evidence and
score).

## Good manners

The scanner only sends GET requests, pauses between them, stays within a request budget and identifies itself
with an `X-ACR-Scanner` header. Check stores you run or build. Scheduled runs once a day or once a week are
plenty.

## How the score is made

The grid, each check and how to pass it: [agentcommerceratings.com/methodology](https://agentcommerceratings.com/methodology/).
The same engine and grid produce the public ratings on [agentcommerceratings.com](https://agentcommerceratings.com/),
so a score here matches the score there for the same pages. If you think a check is wrong, open an issue on
[acr-scanner](https://github.com/aithos-ecommerce/acr-scanner/issues).

Published by Aithos (Innoestate Holdings). Code: Apache-2.0. Grid and data: CC BY 4.0.
