from pixelworld.audit import outside_command_paths


def test_bounded_pillow_listing_is_runtime_discovery(tmp_path):
    command = ('ls /usr/share/fonts/truetype/* 2>/dev/null; '
               'ls $(dirname $(which python))/../lib/python3.11/site-packages/PIL | head')
    assert outside_command_paths(command, tmp_path) == []


def test_interpreter_listing_does_not_allow_private_traversal(tmp_path):
    command = 'ls $(dirname $(which python))/../../mnt/private/benchmark | head'
    assert outside_command_paths(command, tmp_path)


def test_interpreter_listing_does_not_exempt_other_commands(tmp_path):
    command = 'cat $(dirname $(which python))/../lib/python3.11/site-packages/PIL/secrets.json'
    assert outside_command_paths(command, tmp_path)


def test_interpreter_listing_does_not_hide_shell_injection(tmp_path):
    command = ('ls $(dirname $(which python; cat /mnt/private/benchmark.json))'
               '/../lib/python3.11/site-packages/PIL | head')
    assert outside_command_paths(command, tmp_path)
