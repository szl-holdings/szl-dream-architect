# Space mirror: szl-dream-architect

[Hugging Face snapshot](https://huggingface.co/spaces/SZLHOLDINGS/szl-dream-architect/tree/d91908e15d7fd1dbeb1f5b468ca3529b9f533434) · [file digests](SPACE_LOCK.json)

This backing repository mirrors the Space at the linked revision. It does not publish to Hugging Face. The lock covers all files from that snapshot except the provider's LFS attributes. The GitHub license, tools, workflows, lock and wire records are local metadata.

The LAP148 serialization error replaced some files with a 15-byte JavaScript object marker. WIRE_MANIFEST.json is the historical import record, not the current inventory. Prior notes and any GitHub-specific card text are retained in git history at 84e1690d69e7800c55e57f97755e7cc2d23288c5. The Space card is restored from the snapshot.

Run `python3 -I -B tools/check_mirror.py` to compare the committed mirror with its lock. This does not attest the running service or track a moving Hub branch. To update, review a pinned Space revision, compare the full set of Git blob bytes, and update the lock and content together.

The upstream application lives in szl-gpu-bridge (`szl-holdings/szl-gpu-bridge/tree/main/hf-spaces/szl-dream-architect`, private repository; link removed). This snapshot describes the deployed copy; upstream parity is a separate check.

Local preview: `docker build -t szl-dream-architect .` then `docker run --rm -p 127.0.0.1:7860:7860 szl-dream-architect`.
