# Shot and asset metadata

Manifest v1.0 now accepts an optional assets array and optional scene shots arrays. Legacy scene lists remain valid. Each asset declares a unique ID, kind, origin, source, license and review status. An approved status requires a review-evidence string; this is self-reported metadata, not independent licensing verification. Optional SHA256 is syntax-checked, not compared against file bytes.

Shots use scene-relative seconds, globally unique IDs, a visual prompt and references to declared assets. Ordered, non-overlapping intervals must stay within any declared scene duration. Gaps are allowed. Multiple asset references allow compositing later.

The current local slide renderer ignores shot and asset metadata. It must not be described as a licensed-media rendering engine. Actual rights enforcement, asset retrieval, hash verification and shot rendering are later milestones.
