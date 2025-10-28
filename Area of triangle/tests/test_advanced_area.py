import subprocess, sys, os, math

PYTHON = sys.executable
SCRIPT = os.path.join(os.path.dirname(__file__), "..", "advanced_area.py")

def run(cmd, inp=None):
    p = subprocess.run([PYTHON, SCRIPT, *cmd],
                       input=inp.encode() if isinstance(inp, str) else inp,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode().strip(), p.stderr.decode().strip()

def test_cli_single():
    rc, out, err = run(["3", "4"])
    assert rc == 0
    assert math.isclose(float(out), 6.0, rel_tol=1e-12)

def test_stdin_pair():
    rc, out, err = run([], "3 4\n")
    assert rc == 0
    assert math.isclose(float(out), 6.0, rel_tol=1e-12)

def test_stdin_multiple_lines():
    rc, out, err = run([], "3 4\n5 2\n8 7\n")
    assert rc == 0
    vals = list(map(float, out.split()))
    assert vals == [6.0, 5.0, 28.0]

def test_reject_odd_count():
    rc, out, err = run([], "3 4 5")
    assert rc != 0
    assert "even count" in err
