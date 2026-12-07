# Recovering a stalled Hugging Face media upload

The December 8 writing release stalled in Xet/CAS transport. Its native Xet log
recorded repeated `cas::upload_xorb` request timeouts for blocks of about 64 MB.
The generated videos and evaluation records were complete. The normal console
progress log did not contain these transport errors.

After verifying and stopping the single owning uploader, we resumed the frozen
release over conventional LFS. Existing remote files were compared by hash and
identical files were skipped. A one-video upload verified the alternate path;
the remaining batch of 160 LFS files completed in about 53 seconds.

## Recovery procedure

1. Read both the uploader log and Xet's native logs under the configured
   `HF_HOME`/`HF_XET_CACHE` cache. Confirm the failing operation and retain the
   original logs and upload cache.
2. Verify the uploader's exact command, process identity and children. End only
   that uploader before starting a replacement.
3. Freeze a sanitized snapshot and its hashes. Query the target HF repository
   first: compare LFS SHA-256 for large objects and Git blob hashes for ordinary
   files. Skip identical remote files.
4. Set `HF_HUB_DISABLE_XET=1` before starting a fresh SDK or CLI process. Upload
   one missing file, verify its remote hash, then upload the remaining files.
5. Verify every expected path and hash after the commit. Download the writing
   ZIP, run its CRC check, and compare its PDF and case records with the frozen
   sources before reporting full publication complete.

For an already approved, sanitized snapshot with its final repository layout:

```bash
HF_HUB_DISABLE_XET=1 hf upload HuggingFriends/PixelWorld ./frozen_snapshot --repo-type dataset
```

Keep private operator maps, credentials, raw service logs and reference media
outside that snapshot. Use the existing [writing handoff](PAPER_WRITER_HANDOFF.md) for
the release layout and provenance requirements.

If a process exits after creating the dataset commit, read back that revision
and complete the missing verification. Generate a new upload list only from
files whose hashes are missing or differ remotely. Retain successful generation
and scoring records throughout recovery.
