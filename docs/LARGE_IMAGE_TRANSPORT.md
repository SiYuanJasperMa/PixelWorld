# Large image request transport

A provider may return HTTP 413 `Entry too big` after an agent has accumulated
several large input and inspection images. PixelWorld can send immutable image
URLs while preserving every original PNG/JPEG byte and every text part. The
transport does not resize images, change reasoning settings, or trim history.

The Responses proxy retains the original client request in `input.json`, the
actual forwarded request in `native.json`, and image checksums and immutable
URLs in `transport.json`. Image objects are uploaded to the configured HF
dataset and independently checked by checksum before forwarding. Storage
failures wait while keeping the buffered bytes.

This feature is opt-in. Put `lossless_image_transport.local.json` in the
experiment's private `control` directory; the proxy searches a bounded number
of log-directory ancestors and activates only inside `authorized_log_root`.
Never commit the private specification or credential.

```json
{
  "enabled": true,
  "publication_authorized": true,
  "authorized_log_root": "<authorized experiment proxy log root>",
  "minimum_request_bytes": 8388608,
  "cache_root": "<private transport cache>",
  "token_file": "<private HF credential file>",
  "repo_id": "HuggingFriends/PixelWorld",
  "prefix": "transport/images",
  "public_image_host": "https://hf-mirror.com"
}
```

Check that the selected image host returns the exact image bytes and that the
provider can retrieve a known image before activating it. HF direct links can
time out from some providers; an explicitly selected mirror is checksum
verified too. Drain and rotate a backend through the existing segmented
router so active requests finish normally. A host reboot still requires the
normal owning-worker checks in the experiment runbook.

The caller's generation protocol, original input size, request history, and
output budget stay fixed. Other log roots are unaffected.
