"""Run tests in a fresh disposable historical-candidate evaluation stack only."""
import os
from pathlib import Path
import tempfile
import sys
from prepare import PROFILES


def main():
    root = Path(sys.argv[1]).resolve()
    profile = sys.argv[2]
    if os.getenv('GITHUB_ACTIONS') != 'true' or os.getenv('RUNNER_ARCH') != 'ARM64':
        raise SystemExit('Only run on a disposable evaluation runner')
    sys.path.insert(0,str(root/'infrastructure/runtime/scripts'))
    from frappe_ci import isolated, acceptance
    os.chdir(root/'infrastructure/runtime')
    with tempfile.TemporaryDirectory() as tmp:
        stack=isolated(Path(tmp))
        try:
            acceptance(stack,Path(tmp))
            stack.bench('set-config','allow_tests','true')
            for module in PROFILES[profile]['tests']:
                stack.bench('run-tests','--app',profile,'--module',module)
                print('EVALUATION_TEST_PASSED:',module,flush=True)
        finally:
            stack.dc('down','--volumes','--timeout','30')

if __name__=='__main__':main()
