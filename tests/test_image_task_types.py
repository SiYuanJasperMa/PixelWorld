import json
import pytest
from pixelworld.media import contract, task_rules
from pixelworld.runner import generation_task_text


def _case(tmp_path, spec):
    (tmp_path / 'task_spec.json').write_text(json.dumps(spec))
    return tmp_path


@pytest.mark.parametrize('kind', ['image_edit', 't2i'])
def test_image_tasks_require_one_frame(tmp_path, kind):
    base = {'task_type': kind, 'width': 64, 'height': 32, 'frames': 1, 'fps': 1.0, 'audio': None}
    spec = contract(_case(tmp_path, base))
    rules = task_rules(spec)
    assert '(1, 32, 64, 3)' in rules and 'video' not in rules.lower()
    assert 'prompt.txt' in generation_task_text('vision-agent', spec)
    with pytest.raises(ValueError):
        contract(_case(tmp_path, base | {'frames': 2}))


def test_image_edit_uses_source_image(tmp_path):
    spec = contract(_case(tmp_path, {'task_type': 'image_edit', 'width': 8, 'height': 8, 'frames': 1, 'fps': 1.0}))
    assert '`first_frame.png`' in task_rules(spec)
    assert 'There is no input image' in task_rules(contract(_case(tmp_path, {'task_type': 't2i', 'width': 8, 'height': 8, 'frames': 1, 'fps': 1.0})))
