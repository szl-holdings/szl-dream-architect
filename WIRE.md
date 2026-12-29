# Space mirror: szl-dream-architect

[Hugging Face snapshot](https://huggingface.co/spaces/SZLHOLDINGS/szl-dream-architect/tree/3a412e1db7529cc22fe2338dd95e22e6a6805c22) · [file digests and path mapping](SPACE_LOCK.json)

This backing repository preserves the Space at the linked revision. It does not publish to Hugging Face. `SPACE_LOCK.json` covers 13 of the 15 files in the pinned Space. It excludes the provider’s `.gitattributes` and `LICENSE`. GitHub maintains its own `LICENSE`, which matches the pinned Space license at Git blob `778ab935d42c48187da6200716370995e25df96f`. The tools, workflows, lock, wire records and root README are local metadata.

The upstream `README.md` is preserved byte-for-byte at `upstream/README.md.txt`. The `space-lock/v2` record maps that source path to its local path; all other source paths are unchanged. Its original byte count and SHA-256 remain in the lock. The root README retains the local correction that removes the link to the private canonical repository. The archived card is historical source text and may contain obsolete references; it is not a current link or service-status assertion.

The LAP148 serialization error replaced some files with a 15-byte JavaScript object marker. WIRE_MANIFEST.json is the historical import record, not the current inventory. Prior notes and any GitHub-specific card text are retained in git history at 84e1690d69e7800c55e57f97755e7cc2d23288c5. The archived card was recovered from this public repository's pre-correction commit `00fd7a3b06ea466a7d976c1fc25529f65928e401` and verified against the existing Space lock.

Run `python3 -I -B tools/check_mirror.py` to compare the committed mirror with its lock, then `python3 -I -B -m unittest discover -s tools -p 'test_check_mirror.py' -v` to test the verifier. The check enforces the exact mapped path set and source bytes, independent of checkout filters. It does not attest the running service or track a moving Hub branch. To update, review a pinned Space revision, compare the full set of Git blob bytes, and update the lock and content together.

The upstream application lives in szl-gpu-bridge (`szl-holdings/szl-gpu-bridge/tree/main/hf-spaces/szl-dream-architect`, private repository; link removed). Parity with its current private source is a separate check and is not established here.

Local preview: `docker build -t szl-dream-architect .` then `docker run --rm -p 127.0.0.1:7860:7860 szl-dream-architect`.
