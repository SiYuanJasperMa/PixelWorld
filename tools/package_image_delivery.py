"""Package closed image runs, lossless pixels and sanitized full records as ZIP."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pixelworld.config import load_config
from pixelworld.candidate_media import read_candidate
from pixelworld.reuse import run_sources
from tools.prepare_hf_delivery import public_blobs, sanitize

SECRET_KEYS = {'authorization', 'proxy_authorization', 'password', 'api_key',
               'access_token', 'refresh_token', 'id_token', 'secret_key',
               'client_secret', 'cookie', 'x_api_key', 'x_goog_api_key'}


def clean(value, secrets):
    if isinstance(value, dict):
        return {k: '[redacted]' if k.lower().replace('-', '_') in SECRET_KEYS
                else clean(v, secrets) for k, v in value.items()}
    if isinstance(value, list):
        return [clean(v, secrets) for v in value]
    if isinstance(value, str):
        for secret in secrets:
            value = value.replace(secret, '[redacted]')
        return re.sub(r'\bBearer\s+[A-Za-z0-9._~+/=-]+', 'Bearer [redacted]', sanitize(value))
    return value


def package(configs, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError('Use a fresh delivery ZIP filename')
    inventory, files, checksums, seen = [], [], [], set()
    temporary = output.with_suffix(output.suffix + '.tmp')
    with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED,
                         compresslevel=1, allowZip64=True) as archive:
        for config in configs:
            cfg = load_config(config)
            for model in cfg.models:
                secrets = sorted({v for k in [model.provider.env_key, 'HF_TOKEN',
                    'OPENAI_API_KEY', 'PIXELWORLD_API_KEY'] if k
                    for v in [os.environ.get(k)] if v and len(v) >= 8}, key=len, reverse=True)
                expected = set(cfg.case_ids or ())
                accepted, recorded = set(), set()
                folder = cfg.runs_root / model.key / 'vision-agent'
                for run, identity, provenance in run_sources(folder):
                    manifest_path = run / 'run_manifest.json'
                    manifest = json.loads(manifest_path.read_text())
                    case = manifest['case_id']
                    if case not in expected:
                        continue
                    if manifest['status'] == 'running':
                        raise ValueError('Close active runs before packaging')
                    prefix = f"{cfg.inputs_root.name}/{model.key}/vision-agent/{identity}"
                    if prefix in seen:
                        raise ValueError('Duplicate delivery identity')
                    seen.add(prefix)
                    recorded.add(case)
                    valid = manifest['status'] == 'complete' and manifest.get('validation', {}).get('pass')
                    if valid:
                        read_candidate(run / 'workspace', manifest['media_contract'])
                        accepted.add(case)
                    blobs, replacements = public_blobs(run)
                    sources = [p for p in run.rglob('*') if p.is_file()
                        and p.relative_to(run).parts[0] in
                        ('input_snapshot', 'workspace', 'logs', 'trace', 'recording')
                        and not any(x in p.relative_to(run).parts for x in
                            ('.git', '.tmp', 'node_modules', '__pycache__', 'rollout-blobs'))
                        and p.name not in ('auth.json', 'local.key', '.env')
                        and p.suffix not in ('.lock', '.sqlite', '.db')]
                    sources += [manifest_path]
                    if any(p.is_symlink() for p in sources):
                        raise ValueError('Freeze symlinked records to real files before packaging')
                    entries = {str(p.relative_to(run)): p.read_bytes() for p in sources}
                    entries.update(blobs)
                    for name, original in sorted(entries.items()):
                        data = original
                        try:
                            text = original.decode('utf-8')
                        except UnicodeDecodeError:
                            text = None
                        if text is not None:
                            if name.endswith('.json'):
                                text = json.dumps(clean(json.loads(text), secrets), ensure_ascii=False)
                            elif name.endswith('.jsonl'):
                                lines = []
                                for line in text.splitlines():
                                    try:
                                        lines.append(json.dumps(clean(json.loads(line), secrets), ensure_ascii=False))
                                    except ValueError:
                                        lines.append(clean(line, secrets))
                                text = '\n'.join(lines) + '\n'
                            else:
                                text = clean(text, secrets)
                            for old, new in replacements.items():
                                text = text.replace(old, new)
                            data = text.encode()
                        target = prefix + '/' + name
                        archive.writestr(target, data)
                        digest = hashlib.sha256(data).hexdigest()
                        checksums.append(digest + '  ' + target + '\n')
                        files.append({'path': target, 'bytes': len(data), 'sha256': digest,
                                      'original_sha256': hashlib.sha256(original).hexdigest()})
                inventory.append({'benchmark': cfg.inputs_root.name, 'model': model.key,
                    'api_model': model.model, 'expected': len(expected), 'accepted': len(accepted),
                    'recorded_cases': len(recorded), 'missing_case_ids': sorted(expected - recorded),
                    'protocol': cfg.protocol, 'all_closed_attempts_included': True})
        summary = {'schema': 'pixelworld-image-delivery-v1', 'cohorts': inventory,
                   'files': files, 'credentials_excluded': True, 'lossless_pixels_included': True}
        archive.writestr('delivery_manifest.json', json.dumps(summary, indent=2))
        archive.writestr('checksums.sha256', ''.join(checksums))
    with zipfile.ZipFile(temporary) as archive:
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC verification failed')
    temporary.replace(output)
    digest = hashlib.sha256()
    with output.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            digest.update(block)
    Path(str(output) + '.sha256').write_text(digest.hexdigest() + '  ' + output.name + '\n')
    print(json.dumps({'zip': str(output), 'bytes': output.stat().st_size, 'cohorts': inventory}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, action='append', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    package(args.config, args.output)
