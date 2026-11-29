"""Admit public collaborator progress without inventing native run directories."""
import math
import re

from pixelworld.constants import PHYSICS_IQ_COMMIT, PHYSICS_IQ_DATASET_REVISION
from pixelworld import pcve

SCHEMA = 'pixelworld-collaborator-main-v1'
SCOPES = {'physics_iq': (198, 'Verified'), 'rbench': (50, 'Normalized score'),
          'phygenbench': (160, 'Overall'), 'pcve': (129, 'PES')}
SLUG = re.compile(r'[A-Za-z0-9_-]{1,80}$')
HASH = re.compile(r'[0-9a-f]{64}$')


def matching_score(benchmark, source, expected):
    score = source.get('score')
    if (source.get('scored') != expected or source.get('complete') != expected
            or type(score) not in (int, float) or not math.isfinite(score)):
        return None
    lower, upper = (0, 100) if benchmark == 'physics_iq' else (-1, 1) if benchmark == 'pcve' else (0, 1)
    if not lower <= score <= upper:
        return None
    proof = source.get('score_provenance', {})
    if benchmark == 'physics_iq':
        raw = proof.get('raw_verified_score_fraction')
        valid = (proof.get('protocol') == 'Physics-IQ Verified official'
                 and proof.get('upstream_commit') == PHYSICS_IQ_COMMIT
                 and proof.get('dataset_revision') == PHYSICS_IQ_DATASET_REVISION
                 and proof.get('score_unit') == 'percent'
                 and type(raw) in (int, float) and 0 <= raw <= 1
                 and math.isclose(score, 100 * raw, rel_tol=1e-10, abs_tol=1e-10))
    elif benchmark == 'phygenbench':
        valid = (proof.get('version') == 'phygen-gpt61-sol-three-stage-mcq-v1'
                 and proof.get('judge') == 'traex/GPT-6.1-Sol')
    elif benchmark == 'pcve':
        valid = (proof.get('source_revision') == pcve.EVALUATOR_REVISION
                 and proof.get('dataset_revision') == pcve.DATASET_REVISION
                 and proof.get('validated_numeric_physics_cases') == expected)
    else:
        valid = (proof.get('protocol') == 'rbench-common-official-gpt-branch-gpt61-sol-v1'
                 and proof.get('judge') == 'traex/GPT-6.1-Sol')
    return float(score) if valid else None


def project(report):
    if not report:
        return {}, {}
    if report.get('schema') != SCHEMA:
        raise ValueError('Unexpected collaborator progress schema')
    models, labels = {}, {}
    for model, source in report.get('models', {}).items():
        label = source.get('label')
        if (not SLUG.fullmatch(model) or not isinstance(label, str) or not 1 <= len(label) <= 120
                or any(character in label for character in '<>\n\r')
                or not HASH.fullmatch(source.get('admission_manifest_sha256', ''))):
            raise ValueError('Missing validated collaborator identity')
        cells = {}
        for benchmark, (expected, metric) in SCOPES.items():
            raw = source.get('benchmarks', {}).get(benchmark, {})
            complete = raw.get('complete', 0)
            scored = raw.get('scored', 0)
            if type(complete) is not int or not 0 <= complete <= expected or type(scored) is not int or not 0 <= scored <= complete:
                raise ValueError('Invalid collaborator scope counters')
            supplied = raw.get('provided') is True
            score = matching_score(benchmark, raw, expected)
            cells[benchmark] = {'expected': expected, 'metric': metric, 'scored': scored,
                'score': score, 'counts': {'complete': complete, 'pending': expected-complete,
                                          'running': 0, 'exhausted': 0},
                'last_delivery_utc': raw.get('last_delivery_utc') if isinstance(raw.get('last_delivery_utc'), str) else None,
                'collaborator': True, 'provided': supplied,
                'viewer_href': f'collaborator_results.html?benchmark={benchmark}&model={model}',
                'media_provenance': 'admitted_final_compressed_native_size_preview'}
            effort = raw.get('reasoning_effort')
            if effort in ('low', 'medium', 'high', 'xhigh'):
                cells[benchmark]['reasoning_effort'] = effort
        models[model], labels[model] = cells, label
    return models, labels
