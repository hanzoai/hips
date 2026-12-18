import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path

route = runpy.run_path(str(Path(__file__).with_name("forge-route.py")))
target = "git@ssh.hanzo.ai:hanzoai/gen.git"


def probe(cmd):
    return target if "--get-url" in cmd else "a" * 40 + "\tHEAD\n"


class Routes(unittest.TestCase):
    def test_opt_in(self):
        body = route["render"](["hanzoai/gen"] * 2, probe)
        self.assertEqual(body.count("[url "), 1)
        with tempfile.TemporaryDirectory() as root:
            config = Path(root) / "routes"
            config.write_text(body)
            for base in [
                "https://github.com/",
                "git@github.com:",
                "ssh://git@github.com/",
            ]:
                for name in ["hanzoai/gen.git", "hanzoai/genesis.git", "other/gen.git"]:
                    url = base + name
                    actual = subprocess.check_output(
                        [
                            "git",
                            "-c",
                            f"include.path={config}",
                            "ls-remote",
                            "--get-url",
                            url,
                        ],
                        cwd=root,
                        env={"HOME": root, "GIT_CONFIG_NOSYSTEM": "1"},
                        text=True,
                    )
                    self.assertEqual(
                        actual.strip(), target if name == "hanzoai/gen.git" else url
                    )

    def test_fail_closed(self):
        for name in ["../gen", "a/b/c", "x/y.git", "a/b\n", 'a/b"']:
            with self.assertRaises(ValueError):
                route["render"]([name], probe)
        for bad in ["", "redirect", target]:
            with self.assertRaises(ValueError):
                route["render"](["hanzoai/gen"], lambda cmd: bad)


if __name__ == "__main__":
    unittest.main()
