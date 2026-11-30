#!/usr/bin/env python3
"""Replay the Anthropic evidence example against two pinned public RSS fixtures."""

import argparse
import difflib
import hashlib
import json
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree


SOURCE = "https://platform.claude.com/docs/en/release-notes/feed.xml"
REPOSITORY = "https://github.com/bentleypark/aiwatch"
RAW_BASE = "https://raw.githubusercontent.com/bentleypark/aiwatch"
ALERT_EVIDENCE = f"{REPOSITORY}/issues/1570#phase-1-data-read-2026-10-30"
ENTRY_GUID = "https://platform.claude.com/docs/en/release-notes/overview#october-7-2026"
ANNOUNCED_ON = "2026-10-07"
EXCERPT = "from $0.20 USD to $0.10 USD per million tokens: 0.05x the base input price instead of 0.1x."
MAX_BYTES = 2 * 1024 * 1024

CAPTURES = (
    {
        "capture_date": "2026-10-01",
        "commit": "ca6d0060040453efff3605493e8aaa85cf20d3f3",
        "git_blob_sha1": "41cf89decb9b26721a948828ccca1c70d84c5dcf",
        "sha256": "95ad269de9a28e5f1f93d90b6c300c1f02565deb10389608041b492daefcdc29",
        "size_bytes": 197210,
        "capture_record": f"{REPOSITORY}/pull/1576",
    },
    {
        "capture_date": "2026-10-30",
        "commit": "2d0c565e5da781af6009fc7526be61c967ce5d08",
        "git_blob_sha1": "2a8196ebc6c3b42235c8bc5b0fd5ac9b259cfeb3",
        "sha256": "01042b690b4c4267a4ad7c1b1e7098f2c5725564daad35dfb8600ea70b83daca",
        "size_bytes": 58571,
        "capture_record": f"{REPOSITORY}/pull/1866",
    },
)


class ListItems(HTMLParser):
    """Recover plain text from the top-level list items in an RSS description."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.parts = []
        self.items = []

    def handle_starttag(self, tag, attrs):
        if tag == "li":
            self.depth += 1

    def handle_endtag(self, tag):
        if tag == "li" and self.depth:
            self.depth -= 1
            if not self.depth:
                self.items.append(" ".join("".join(self.parts).split()))
                self.parts.clear()

    def handle_data(self, data):
        if self.depth:
            self.parts.append(data)


def read_capture(capture, local_file):
    day = capture["capture_date"]
    path = f"worker/src/__tests__/fixtures/anthropic-release-notes-{day}.xml"
    revision_path = f"{capture['commit']}/{path}"
    raw_url = f"{RAW_BASE}/{revision_path}"
    if local_file:
        with local_file.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
    else:
        request = Request(raw_url, headers={"User-Agent": "VeriProof-provider-change-example/1.0"})
        with urlopen(request, timeout=20) as stream:
            data = stream.read(MAX_BYTES + 1)

    if len(data) > MAX_BYTES:
        raise ValueError(f"{day} capture exceeds the {MAX_BYTES}-byte read limit")
    sha256 = hashlib.sha256(data).hexdigest()
    git_blob_sha1 = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
    if (len(data), sha256, git_blob_sha1) != (
        capture["size_bytes"], capture["sha256"], capture["git_blob_sha1"]
    ):
        raise ValueError(f"{day} capture failed integrity verification")

    channel = ElementTree.fromstring(data).find("channel")
    if channel is None or not channel.findall("item"):
        raise ValueError(f"{day} capture does not contain RSS entries")
    matching = [item for item in channel.findall("item") if item.findtext("guid") == ENTRY_GUID]
    if len(matching) > 1:
        raise ValueError(f"{day} capture contains duplicate announcement identifiers")

    excerpt = None
    if matching:
        publication_date = parsedate_to_datetime(matching[0].findtext("pubDate", ""))
        if publication_date.date().isoformat() != ANNOUNCED_ON:
            raise ValueError(f"{day} capture contains an unexpected RSS publication date")
        parser = ListItems()
        parser.feed(matching[0].findtext("description", ""))
        parser.close()
        relevant = [item for item in parser.items if "prompt cache reads on Claude Sonnet 5.5" in item]
        if len(relevant) != 1 or EXCERPT not in relevant[0]:
            raise ValueError(f"{day} capture does not contain the expected price announcement")
        excerpt = EXCERPT

    return {
        **capture,
        "repository_snapshot": f"{REPOSITORY}/blob/{revision_path}",
        "raw_snapshot": raw_url,
        "entry_present": bool(matching),
        "exact_excerpt": excerpt,
    }


def replay(before_file, after_file):
    before = read_capture(CAPTURES[0], before_file)
    after = read_capture(CAPTURES[1], after_file)
    if before["entry_present"] or not after["entry_present"]:
        raise ValueError("Expected the announcement to appear only in the later capture")

    excerpt_diff = "\n".join(difflib.unified_diff(
        [], [after["exact_excerpt"]], fromfile=before["capture_date"],
        tofile=after["capture_date"], lineterm="",
    ))
    return {
        "schema": "veriproof.provider-change-example.v1",
        "provider": "Anthropic",
        "provider_feed": SOURCE,
        "announcement_date": ANNOUNCED_ON,
        "announcement_id": ENTRY_GUID,
        "change": {
            "model": "Claude Sonnet 5.5",
            "metric": "prompt cache reads",
            "unit": "USD per million tokens",
            "previous_rate_reported_by_provider": "0.20",
            "new_rate_reported_by_provider": "0.10",
            "scope": "historical announcement",
        },
        "alert": {
            "system": "AIWatch",
            "title": "Anthropic — pricing (2026-10-07)",
            "sent_at_utc": "2026-10-07T18:02:00Z",
            "time_precision": "minute",
            "evidence": ALERT_EVIDENCE,
            "evidence_scope": "operator-confirmed delivery documented in issue #1570",
        },
        "snapshots": [before, after],
        "excerpt_diff": excerpt_diff,
        "verification_scope": "integrity of repository fixtures and the selected announcement excerpt",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before-file", type=Path, help="Read a local copy of the October 1 RSS fixture")
    parser.add_argument("--after-file", type=Path, help="Read a local copy of the October 30 RSS fixture")
    args = parser.parse_args()
    try:
        receipt = replay(args.before_file, args.after_file)
    except (OSError, URLError, ValueError, ElementTree.ParseError) as exc:
        parser.exit(1, f"Replay failed: {exc}\n")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
