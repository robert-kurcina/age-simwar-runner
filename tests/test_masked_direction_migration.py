"""R2 compatibility for the relocated masked Direction command."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from age_runtime.mythos import mythos
from narrative.scripts import masked_direction as current
from tools import masked_direction as legacy


class MaskedDirectionMigrationTests(unittest.TestCase):
    def test_import_alias(self):
        self.assertIs(legacy, current)

    def test_cli_and_read_only_equivalence(self):
        root = Path(__file__).resolve().parents[1]
        commands = [
            ["-m", "narrative.scripts.masked_direction"],
            ["-m", "tools.masked_direction"],
            ["tools/masked_direction.py"],
        ]
        with tempfile.TemporaryDirectory() as tmp:
            checkpoint = Path(tmp) / "session.json"
            mythos.start("boothbay-integrated", checkpoint, 42)
            before = checkpoint.read_bytes()
            expected = current.select(current.evidence(checkpoint), 42)
            for args, value in (([], expected["cue"]), (["--private-record"], expected)):
                outputs = []
                for cmd in commands:
                    with self.subTest(cmd=cmd, args=args):
                        output = subprocess.check_output(
                            [sys.executable, *cmd, str(checkpoint), "--seed", "42", *args],
                            cwd=root,
                        )
                        self.assertEqual(json.loads(output), value)
                        self.assertEqual(checkpoint.read_bytes(), before)
                        outputs.append(output)
                self.assertEqual(len(set(outputs)), 1)
            mythos.verify(mythos.read(checkpoint))


if __name__ == "__main__":
    unittest.main()
