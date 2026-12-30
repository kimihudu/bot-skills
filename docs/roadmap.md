# Roadmap

The single source of valid `Roadmap-Stage` values. One platform milestone per stage; specs live in `docs/specs/`.
Only the TOML block between the markers is machine-read by `scripts/trace_check.py`.

<!-- roadmap-stages:start -->
```toml
[traceability]
stale_days = 14
default_spec_doc = "docs/specs/jobs.md"

[[stages]]
id = "S1"
milestone = "Daily jobs live"
status = "done"
spec_doc = "docs/specs/jobs.md"

[[stages]]
id = "S2"
milestone = "Agent workflow kit"
status = "in-progress"
spec_doc = "docs/specs/workflow-kit.md"

[[stages]]
id = "S3"
milestone = "Local MCP bridge"
status = "specced"
spec_doc = "docs/specs/workflow-kit.md"
```
<!-- roadmap-stages:end -->
