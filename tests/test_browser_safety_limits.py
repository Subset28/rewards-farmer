import os
import sys
import time
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import browser


class TestBrowserStabilityGuards(unittest.TestCase):
	def test_close_driver_forces_kill_when_quit_hangs(self):
		proc = mock.Mock()
		proc.poll.return_value = None
		hung_driver = types.SimpleNamespace(
			quit=lambda: time.sleep(5),
			service=types.SimpleNamespace(process=proc),
		)

		with mock.patch.object(browser, "CLOSE_QUIT_TIMEOUT_SECONDS", 0.05), \
			mock.patch("run_lock.kill_orphaned_browsers") as kill_orphans, \
			mock.patch("run_lock.clear_stale_browser_locks"):
			start = time.monotonic()
			browser.close_driver(hung_driver, "tester", "/tmp/profile")
			elapsed = time.monotonic() - start

		self.assertLess(elapsed, 1.0)
		proc.kill.assert_called_once()
		kill_orphans.assert_called_once_with("/tmp/profile")

	def test_headless_options_cap_renderer_processes_and_heap(self):
		acct = types.SimpleNamespace(name="default", user_data_dir="/tmp/p", profile_name="Default")
		with mock.patch.object(browser, "HEADLESS", True), \
			mock.patch.object(browser, "VIRTUAL_DISPLAY", True), \
			mock.patch.object(browser, "has_gpu_device", return_value=False):
			opts = browser.build_options(acct)

		args = opts.arguments
		self.assertIn("--renderer-process-limit=2", args)
		self.assertIn("--js-flags=--max-old-space-size=512", args)
		self.assertNotIn("--ignore-gpu-blocklist", args)


if __name__ == "__main__":
	unittest.main()
