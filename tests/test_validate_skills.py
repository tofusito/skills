import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("validate_skills", ROOT / "scripts/validate_skills.py")
vs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vs)

# Samples are built from pieces so this file does not trip the guard itself.
AT, DOT = "@", "."


def kinds(line):
    return [kind for kind, rx in vs.LEAKS if rx.search(line)]


class PrivacyGuard(unittest.TestCase):
    def test_flags_private_data(self):
        self.assertEqual(kinds("ssh 192" + DOT + "168.1.20"), ["private IP address"])
        self.assertEqual(kinds("host 10" + DOT + "0.0.5:8080"), ["private IP address"])
        self.assertEqual(kinds("mail jane" + AT + "gmail" + DOT + "com"), ["email address"])
        self.assertEqual(kinds("cd " + "/home/" + "jane/notes"), ["personal path"])
        self.assertEqual(kinds("ls " + "/va" + "ult/Inbox"), ["personal path"])
        self.assertEqual(kinds("token ghp_" + "a" * 36), ["token"])
        self.assertEqual(kinds("vpn 100" + DOT + "101.7.3"), ["private IP address"])
        self.assertEqual(kinds("open nas" + DOT + "local"), ["local host name"])
        self.assertEqual(kinds("cd " + "/home/" + "Bob"), ["personal path"])

    def test_allows_placeholders(self):
        for line in ["write to someone" + AT + "example" + DOT + "com",
                     "python3 audit.py /path/to/vault",
                     "replace /home/... with a placeholder",
                     "public DNS 8.8.8.8 and version 1.10.2.3",
                     "git clone git" + AT + "github" + DOT + "com:org/repo", "npm i left-pad" + AT + "1.3.0",
                     "read the manual"]:
            self.assertEqual(kinds(line), [], line)

    def test_repo_is_clean(self):
        self.assertEqual(list(vs.leaks()), [])


if __name__ == "__main__":
    unittest.main()
