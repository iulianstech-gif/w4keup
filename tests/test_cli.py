import unittest
from unittest.mock import patch

from w4keup.cli import _is_loopback, main


class LoopbackValidationTests(unittest.TestCase):
    def test_accepts_loopback_addresses(self):
        for target in ("localhost", "LOCALHOST", "127.0.0.1", "127.0.0.2", "::1"):
            with self.subTest(target=target):
                self.assertTrue(_is_loopback(target))

    def test_rejects_non_loopback_hosts(self):
        for target in ("192.168.1.1", "example.com"):
            with self.subTest(target=target):
                self.assertFalse(_is_loopback(target))


class CommandTests(unittest.TestCase):
    @patch("w4keup.cli.subprocess.run")
    def test_passes_supported_options_to_nmap(self, run):
        run.return_value.returncode = 0

        result = main(["-n", "-sV", "127.0.0.1"])

        self.assertEqual(result, 0)
        run.assert_called_once_with(["nmap", "-n", "-sV", "127.0.0.1"], check=False)

    @patch("w4keup.cli.subprocess.run")
    def test_rejects_non_loopback_target_without_running_nmap(self, run):
        result = main(["-n", "192.168.1.1"])

        self.assertEqual(result, 2)
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
