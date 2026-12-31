#!/usr/bin/env python3
"""Exact-diff guard: only approved region, AdBlock, LOL direct-rule, and allow-lan patches may differ from upstream."""
from pathlib import Path
import importlib.util

spec = importlib.util.spec_from_file_location("personal_sync", "scripts/sync.py")
sync = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(sync)

upstream = sync.get_text(sync.UPSTREAM_RAW)
generated = Path("mihomoScript.js").read_text(encoding="utf-8")
sync.audit_generated(upstream, generated)

# Negative controls: unrelated DNS and region-matching edits must be rejected.
# Each anchor must exist first: if upstream renames it, fail here with a clear
# message instead of silently testing an unmutated copy. The region anchor
# uses VIP香港, which upstream has not adopted; the previous Germany anchor
# vanished when upstream adopted the Germany group with its own regex.
negative_controls = (
    ("const commonDnsKeywords = [", "const commonDnsKeywords = []; // unauthorized change\nconst commonDnsKeywords = ["),
    ("(?=.*(?<![A-Za-z])VIP(?![A-Za-z]))(?!.*(?:🇺🇸|美国|", "(?=.*VIP)(?!.*(?:🇺🇸|美国|"),
)
for anchor, replacement in negative_controls:
    if anchor not in generated:
        raise SystemExit(f"Negative-control anchor missing (upstream renamed?): {anchor}")
    mutated = generated.replace(anchor, replacement, 1)
    try:
        sync.audit_generated(upstream, mutated)
    except RuntimeError:
        pass
    else:
        raise SystemExit("Audit accepted an unauthorized mutation.")

print("Exact patch-boundary audit passed; unauthorized DNS/VIP-region mutations were rejected.")
