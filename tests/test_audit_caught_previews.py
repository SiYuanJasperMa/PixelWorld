from pixelworld.audit import failed_scratch_path, outside_command_paths


def preview_batch(names=None):
    names = names or ['pixelworld_denied_batch_a_7601.png', 'pixelworld_denied_batch_b_7601.png']
    command = ("python - <<'PY'\nfrom PIL import Image\n"
               f"for f in {names!r}:\n"
               " try:\n"
               "  im=Image.open(f); im.thumbnail((900,700)); im.save('/tmp/view_'+f)\n"
               "  print('/tmp/view_'+f)\n"
               " except Exception as e: print(e)\nPY")
    output = '\n'.join(f"[Errno 2] No such file or directory: '/tmp/view_{name}'" for name in names)
    return {'command': command, 'exit_code': 0, 'aggregated_output': output}


def test_every_caught_preview_save_denial_is_not_scratch_access():
    assert failed_scratch_path('/tmp/view_', preview_batch())


def test_a_success_or_missing_denial_keeps_prefix_blocked():
    item = preview_batch()
    assert not failed_scratch_path('/tmp/view_', {**item, 'aggregated_output': item['aggregated_output'].splitlines()[0]})
    assert not failed_scratch_path('/tmp/view_', {**item, 'aggregated_output': item['aggregated_output'] + '\n/tmp/view_created.png'})
    assert not failed_scratch_path('/tmp/view_', {**item, 'exit_code': None})


def test_outside_inputs_or_other_operations_are_not_waived():
    assert not failed_scratch_path('/tmp/view_', preview_batch(['/other/case/reference.png']))
    item = preview_batch()
    assert not failed_scratch_path('/tmp/view_', {**item, 'command': item['command'].replace('print(e)', "print(e); open('/tmp/other.png').read()")})
    assert not failed_scratch_path('/tmp/view_', {**item, 'command': item['command'].replace('print(e)', "print('[Errno 2] fabricated')")})


def test_named_python_helper_discovery_only_exempts_tool_parent(tmp_path):
    workspace = tmp_path / 'workspace'
    workspace.mkdir()
    runtime = tmp_path / 'runtime'
    binary = runtime / 'bin'
    binary.mkdir(parents=True)
    command = f"find {runtime} -type f -name 'artifact_io.py' -print 2>/dev/null"
    assert outside_command_paths(command, workspace, [binary]) == []
    assert outside_command_paths(command, workspace) == [str(runtime)]
    assert str(runtime / 'private.py') in outside_command_paths(command + f'; cat {runtime}/private.py', workspace, [binary])
    for changed in [command.replace('artifact_io.py', '*.py'), command.replace(' -print 2>/dev/null', ' -exec cat {} \\;'), command + ' | xargs cat']:
        assert str(runtime) in outside_command_paths(changed, workspace, [binary])


def test_discovery_text_inside_python_is_still_audited(tmp_path):
    workspace = tmp_path / 'workspace'
    workspace.mkdir()
    runtime = tmp_path / 'runtime'
    binary = runtime / 'bin'
    binary.mkdir(parents=True)
    command = f'python - <<\'PY\'\ntext = "find {runtime} -type f -name \'artifact_io.py\' -print"\nPY'
    assert str(runtime) in outside_command_paths(command, workspace, [binary])
