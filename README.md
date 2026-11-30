# SignalIndex — Public Proof & Two-URL Evaluation

**VeriProof Systems** · Kristin, Founder · ailoopguard.support@gmail.com

SignalIndex is a local-first, source-linked pricing and platform-change evidence workflow: observations, operator review, local SQLite history, CSV export and SHA-256 comparison receipts. A digest shows a byte difference, **not** vendor authenticity, a verified price, or a certified production system.

**Commercial listing:** [SignalIndex — $2,500 perpetual commercial license](https://ailoopguard.gumroad.com/l/jygsd) · [Gumroad](https://gumroad.com)

## Inspect before buying

- [Source-free conceptual architecture](architecture.md)
- [Clearly synthetic SHA-256 receipt example](sample-receipt.json)
- [Free two-URL HTTPS diagnostic](verify_two_urls.py) — standard-library Python; run `python3 verify_two_urls.py https://example.com https://example.org`. Fetches up to 256 KiB per URL; reports content hashes, **not verified prices**.

The diagnostic is an informational preview, **not** the commercial product. This public repository excludes proprietary source, private signing material, buyer data, audit ledgers, and commercial ZIPs. Commercial availability is distinct from independent security certification or successful paid customer activation.

## Evidence behind a real pricing alert

On October 7, 2026, Anthropic announced that Claude Sonnet 5.5 prompt-cache reads fell from $0.20 to $0.10 USD per million tokens. [AIWatch's operator documented the alert at 18:02 UTC](https://github.com/bentleypark/aiwatch/issues/1570#phase-1-data-read-2026-10-30).

| Feed capture | October 7 announcement |
| --- | --- |
| [October 1, 2026](https://github.com/bentleypark/aiwatch/blob/ca6d0060040453efff3605493e8aaa85cf20d3f3/worker/src/__tests__/fixtures/anthropic-release-notes-2026-10-01.xml) | Absent |
| [October 30, 2026](https://github.com/bentleypark/aiwatch/blob/2d0c565e5da781af6009fc7526be61c967ce5d08/worker/src/__tests__/fixtures/anthropic-release-notes-2026-10-30.xml) | Present. The announcement gives both rates. |

> from $0.20 USD to $0.10 USD per million tokens: 0.05x the base input price instead of 0.1x.

[Open the evidence record](provider-change-receipt.json) for the raw capture links, SHA-256 digests, and excerpt diff.

**Offline HTML.** Open the [HTML file on GitHub](VeriProof_Provider_Change_Example.html), select **Download raw file** (the down-arrow icon), then open the saved `.html` file in your browser.

The [replay script](replay_provider_change.py) uses Python 3 and internet access. It verifies both pinned captures and reproduces the evidence record.

```sh
python3 replay_provider_change.py
```

The historical rate comes from the release announcement, and delivery comes from the operator's public record.

## Rights and evaluation
See [RIGHTS.md](RIGHTS.md) and the [public rights policy](https://daytonkristin.github.io/veriproof/rights.html). Existing permissions and lawful exceptions remain unaffected. No new general software or model-training license is granted.
