"""A drawing helper named curl is not the shell network client."""
from pixelworld.audit import invokes_network

def test_python_drawing_calls_inside_written_source_are_not_network():
    command = "cat > generate.py <<'PY'\ndef curl(points, width):\n    return points\ncurl([(1, 2), (3, 4)], 2)\nPY\npython generate.py"
    assert not invokes_network(command)

def test_python_replacement_literal_is_not_a_network_command():
    command = "python - <<'PY'\ns = s.replace('curl([(1,2)], 2)', '''curl([(3,4)], 2)''')\nPY"
    assert not invokes_network(command)

def test_python_list_methods_and_division_are_not_shell_clients():
    assert not invokes_network("cat > generate.py <<'PY'\ncurl=[]\ncurl.append((1, 2))\nPY")
    assert not invokes_network("python - <<'PY'\nfor j in range(nc):\n    t=j/nc; u=min(1,t+0.5/nc)\nPY")

def test_real_network_operations_are_still_rejected():
    for command in ["curl https://example.com", "env curl -L https://example.com",
                    "python generate.py; /usr/bin/curl https://example.com",
                    "python - <<'PY'\nrequests.get('https://example.com')\nPY"]:
        assert invokes_network(command)

def test_network_shell_calls_inside_python_are_still_rejected():
    assert invokes_network("python - <<'PY'\nimport os\nos.system('curl https://example.com')\nPY")
    assert invokes_network("cat > generate.py <<'PY'\nimport subprocess\nsubprocess.run(['curl', 'https://example.com'])\nPY")
