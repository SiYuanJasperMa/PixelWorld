
from tools.collaborator_main_status import project
from tools.build_main_suite_status import render
from pixelworld.constants import PHYSICS_IQ_COMMIT, PHYSICS_IQ_DATASET_REVISION


def report():
    return {'schema': 'pixelworld-collaborator-main-v1', 'models': {'claude-opus-5-5': {
        'label': 'Claude Opus 5.5', 'admission_manifest_sha256': 'a'*64,
        'private_root': '/mnt/private-do-not-publish', 'benchmarks': {'phygenbench': {
            'provided': True, 'complete': 160, 'scored': 160, 'score': 0.7, 'reasoning_effort': 'high',
            'score_provenance': {'version': 'phygen-gpt61-sol-three-stage-mcq-v1',
                                 'judge': 'traex/GPT-6.1-Sol'}}}}}}


def test_collaborator_score_requires_current_judge_and_complete_scope():
    source = report()
    cells, _ = project(source)
    assert cells['claude-opus-5-5']['phygenbench']['score'] == 0.7
    source['models']['claude-opus-5-5']['benchmarks']['phygenbench']['score_provenance']['judge'] = 'gpt55'
    assert project(source)[0]['claude-opus-5-5']['phygenbench']['score'] is None
    source = report()
    source['models']['claude-opus-5-5']['benchmarks']['phygenbench']['scored'] = 159
    assert project(source)[0]['claude-opus-5-5']['phygenbench']['score'] is None


def test_collaborator_projection_drops_private_fields_and_marks_unsupplied_benchmark():
    cells, labels = project(report())
    assert '/mnt/' not in str(cells)
    assert cells['claude-opus-5-5']['rbench']['provided'] is False
    assert cells['claude-opus-5-5']['rbench']['score'] is None
    status = {'protocol': 'pixelworld-main-suite-20261124', 'updated_utc': '',
              'models': cells, 'collaborator_labels': labels, 'references': {},
              'harness_progress': {}, 'photographic_scores': {}, 'publication_coverage': {},
              'photographic_progress': {}}
    page = render(status)
    assert 'Claude Opus 5.5' in page
    assert 'collaborator_results.html?benchmark=phygenbench' in page
    assert '合作者未提供' in page


def test_verified_fraction_must_be_explicitly_converted_to_percentage():
    source = report()
    cell = {'provided': True, 'complete': 198, 'scored': 198, 'score': 50,
            'score_provenance': {'protocol': 'Physics-IQ Verified official',
                'upstream_commit': PHYSICS_IQ_COMMIT, 'dataset_revision': PHYSICS_IQ_DATASET_REVISION,
                'score_unit': 'percent', 'raw_verified_score_fraction': 0.5}}
    source['models']['claude-opus-5-5']['benchmarks']['physics_iq'] = cell
    assert project(source)[0]['claude-opus-5-5']['physics_iq']['score'] == 50
    cell['score'] = 0.5
    assert project(source)[0]['claude-opus-5-5']['physics_iq']['score'] is None
