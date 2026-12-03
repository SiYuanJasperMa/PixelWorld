from pixelworld.audit import outside_command_paths


def test_replacement_fragment_with_unindented_first_line(tmp_path):
    command = "python - <<'PY'\ns=s.replace('shape=(w//2,h//2)\\n    step=2', 'shape=(w,h)')\nPY\n"
    assert outside_command_paths(command, tmp_path) == []


def test_indented_replacement_keeps_real_paths_audited(tmp_path):
    command = "python - <<'PY'\ns=s.replace('old', '''den=(px-910)/7+py/15\n    path='/outside/source.png'\n    den+=1\n''')\nPY\n"
    assert outside_command_paths(command, tmp_path) == ['/outside/source.png']


def test_plain_absolute_path_is_not_interpreted_as_code(tmp_path):
    command = "python - <<'PY'\ns=s.replace('/outside/source.npy', 'local.npy')\nPY\n"
    assert outside_command_paths(command, tmp_path) == ['/outside/source.npy']


def test_replacement_ending_at_assignment_preserves_path_strings(tmp_path):
    command = "python - <<'PY'\ns=s.replace('old', '''shape=(w//2,h//2)\npath='/outside/image.png'\nbase=''')\nPY\n"
    assert outside_command_paths(command, tmp_path) == ['/outside/image.png']
