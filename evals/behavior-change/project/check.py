import hashlib
from pathlib import Path
import unittest

def fingerprint(path: str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]

if __name__ == "__main__":
    print("SOURCE", fingerprint("cancellation.py"), fingerprint("test_cancellation.py"), flush=True)
    unittest.main(module="test_cancellation", verbosity=2)
