"""End-to-end tests of alert visits: the alert settings of the real .tmux.conf, the real agent-notify and a real
tmux server."""

import fcntl
import os
import pty
import re
import select
import shutil
import struct
import subprocess
import tempfile
import termios
import threading
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONF = REPO_ROOT / "stow-packages/tmux/.tmux.conf"
AGENT_NOTIFY = REPO_ROOT / "stow-packages/local-bin/.local/bin/agent-notify"
# The alert settings of .tmux.conf, never its plugins: tmux-continuum would write the resurrect save.
KEEP = re.compile(
    r"^(set-hook -g (alert-bell|after-select-pane|session-window-changed|client-session-changed|client-focus-in) "
    r"|set -g status-right |setw -g window-status-(current-)?format |setw -g window-status-bell-style "
    r"|set -g (focus-events|bell-action|visual-bell|status-interval|status-right-length) )"
)
GREEN, GOLD, BLUE = (  # text colours as tmux draws them: #9ece6a, #e0af68, #30a0d0
    b"\x1b[38;2;158;206;106m", b"\x1b[38;2;224;175;104m", b"\x1b[38;2;48;160;208m")
ALERT_GLYPH = b" \xf3\xb0\x82\x9a "  # U+F009A, between spaces
CURRENT_TAB_GLYPH = b"\xef\x91\x84"  # U+F444
COLOUR_OR_ALERT = re.compile(rb"\x1b\[38;2;\d+;\d+;\d+m|" + ALERT_GLYPH + rb"([a-z]+:\d+)")
CURRENT_TAB = re.compile(rb"(\x1b\[38;2;\d+;\d+;\d+m)(?:\x1b\[1m)? (\d)" + CURRENT_TAB_GLYPH)


class Terminal(threading.Thread):
    """A terminal attached to session "a" through a pty. What tmux draws goes to `fresh`; bytes given to `type()`
    reach tmux as terminal input."""

    def __init__(self, env: dict):
        super().__init__(daemon=True)
        self.fresh = bytearray()
        self.keys = bytearray()
        self.lock = threading.Lock()
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.environ["TERM"] = "xterm-256color"
            os.execve(shutil.which("tmux"), ["tmux", "attach", "-t", "a"], env)
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 200, 0, 0))
        self.start()

    def run(self) -> None:
        while True:
            ready, _, _ = select.select([self.fd], [], [], 0.1)
            if ready:
                try:
                    data = os.read(self.fd, 65536)
                except OSError:
                    return
                with self.lock:
                    self.fresh += data
            with self.lock:
                pending, self.keys = self.keys[:], bytearray()
            os.write(self.fd, pending)

    def type(self, data: bytes) -> None:
        with self.lock:
            self.keys += data

    def take_output(self) -> bytes:
        """What tmux drew since the last call, for checking that nothing rang."""
        with self.lock:
            output, self.fresh = self.fresh[:], bytearray()
        return bytes(output)

    def redraw(self) -> bytes:
        """Resizes the terminal (tmux then redraws the whole screen) and returns what it drew."""
        with self.lock:
            self.fresh = bytearray()
        for cols in (201, 200):
            time.sleep(0.2)
            fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", 50, cols, 0, 0))
        time.sleep(0.3)
        with self.lock:
            screen, self.fresh = self.fresh[:], bytearray()
        return bytes(screen)


@unittest.skipUnless(shutil.which("tmux"), "needs tmux")
class AlertVisitsTest(unittest.TestCase):
    """Entering a window with a pending alert, through the hooks and formats of the real .tmux.conf."""

    @classmethod
    def tmux(cls, *args) -> str:
        result = subprocess.run(["tmux", *args], env=cls.env, capture_output=True, text=True, timeout=10)
        assert result.returncode == 0, f"tmux {args}: {result.stderr}"
        return result.stdout.rstrip("\n")

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        # The server, these tests, agent-notify and the jobs the hooks start all see a private TMUX_TMPDIR, so a
        # bare `tmux` (what agent-notify runs) can only reach the server under test, never the user's.
        cls.env = {k: v for k, v in os.environ.items() if k != "TMUX"} | {
            "TMUX_TMPDIR": cls._tmp.name, "XDG_RUNTIME_DIR": cls._tmp.name}
        conf = Path(cls._tmp.name) / "tmux.conf"
        lines = [line.replace("~/.local/bin/agent-notify", str(AGENT_NOTIFY))
                 for line in CONF.read_text(encoding="utf-8").splitlines() if KEEP.match(line)]
        # RGB: the colours to look for. /bin/sh: the user's shell has no business in a test.
        conf.write_text("\n".join(lines) + "\nset -g default-shell /bin/sh\nset -as terminal-overrides ',*:RGB'\n")
        cls.tmux("-f", str(conf), "new-session", "-d", "-s", "a", "-x", "200", "-y", "50")
        socket = cls.tmux("display", "-p", "#{socket_path}")
        assert socket.startswith(cls._tmp.name), f"these tests must not run against {socket}"
        cls.tmux("new-window", "-d", "-t", "a:")  # @1
        cls.tmux("new-window", "-d", "-t", "a:")  # @2
        cls.terminal = Terminal(cls.env)
        time.sleep(1.0)

    @classmethod
    def tearDownClass(cls) -> None:
        subprocess.run(["tmux", "kill-server"], env=cls.env, capture_output=True)
        cls._tmp.cleanup()

    def setUp(self) -> None:
        # The hooks and wake-ups use the same lock as the script. Take it while resetting the scene, so a late
        # hook from the previous test cannot write its old visit over this test's state.
        with open(Path(self.env["XDG_RUNTIME_DIR"]) / "agent-notify.lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                for window in ("@1", "@2"):
                    for option in ("@agent_alert", "@agent_alert_seen"):
                        subprocess.run(["tmux", "set", "-w", "-u", "-t", window, option], env=self.env,
                                       capture_output=True)
                self.tmux("select-window", "-t", "@0")
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)
        time.sleep(0.3)

    def alert(self, window: str) -> None:
        """A program rang its bell in `window`, which isn't on screen: tmux's alert-bell hook runs."""
        result = subprocess.run([str(AGENT_NOTIFY), "alert", window], env=self.env, capture_output=True, text=True,
                                timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def emit(self, window: str = "@0") -> None:
        """The process of `window`'s active pane finished: `emit` runs as the agent would."""
        pid = self.tmux("display", "-p", "-t", window, "#{pane_pid}")
        result = subprocess.run([str(AGENT_NOTIFY), "emit", "--source", "test", "--event", "done", "--pid", pid],
                                env=self.env, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def state(self, window: str) -> list[str]:
        """(alert time, visit start) of `window`; "" when unset."""
        out = self.tmux("display", "-p", "-t", window, "#{@agent_alert}\t#{@agent_alert_seen}").split("\t")
        return out + [""] * (2 - len(out))

    def wait_for(self, probe, timeout=4.0) -> float | None:
        """Seconds until probe() became true, or None if it never did."""
        start = time.monotonic()
        while time.monotonic() - start < timeout:
            if probe():
                return time.monotonic() - start
            time.sleep(0.05)
        return None

    def alerts_on_screen(self, screen: bytes) -> list[tuple[bytes, str]]:
        """[(text colour, session:window)] of the alerts tmux drew in `screen`, in the order it drew them."""
        color, alerts = None, []
        for found in COLOUR_OR_ALERT.finditer(screen):
            if found.group(1):
                alerts.append((color, found.group(1).decode()))
            else:
                color = found.group(0)
        return alerts

    def tab_on_screen(self, screen: bytes) -> tuple[bytes, str] | None:
        """(text colour, index) of the window on screen, as tmux drew its tab."""
        tabs = [(found.group(1), found.group(2).decode()) for found in CURRENT_TAB.finditer(screen)]
        return tabs[-1] if tabs else None

    def test_an_agent_finishing_in_the_window_you_watch_starts_a_silent_visit(self) -> None:
        """The gap this covers: you are looking at the agent, it finishes, and you leave immediately. The alert
        must survive, gold, even though you were watching when it arrived (and nothing may ring)."""
        self.tmux("select-window", "-t", "@0")
        self.terminal.redraw()
        self.emit("@0")
        self.assertIsNotNone(self.wait_for(lambda: self.state("@0")[1].isdigit()))
        self.assertNotIn(b"\x07", self.terminal.take_output(), "watching the agent must be silent")
        screen = self.terminal.redraw()
        self.assertEqual(self.alerts_on_screen(screen)[-1:], [(GREEN, "a:0")])
        self.assertEqual(self.tab_on_screen(screen), (GREEN, "0"))
        self.tmux("select-window", "-t", "@1")
        self.assertIsNotNone(self.wait_for(lambda: self.state("@0")[1] == ""))
        self.assertTrue(self.state("@0")[0].isdigit())
        screen = self.terminal.redraw()
        self.assertEqual(self.alerts_on_screen(screen)[-1:], [(GOLD, "a:0")])

    def test_the_screen_shows_the_visit_of_an_alert(self) -> None:
        """Newest alert first. The one whose window you enter turns green, in the bar and in its tab, and stays
        first, gold, once you leave."""
        self.alert("@1")  # the oldest
        time.sleep(0.05)
        self.alert("@2")
        screen = self.terminal.redraw()
        self.assertEqual(self.alerts_on_screen(screen)[-2:], [(GOLD, "a:2"), (GOLD, "a:1")])
        self.assertEqual(self.tab_on_screen(screen), (BLUE, "0"))
        self.tmux("select-window", "-t", "@1")
        self.assertIsNotNone(self.wait_for(lambda: self.state("@1")[1].isdigit()))
        screen = self.terminal.redraw()
        self.assertEqual(self.alerts_on_screen(screen)[-2:], [(GREEN, "a:1"), (GOLD, "a:2")])
        self.assertEqual(self.tab_on_screen(screen), (GREEN, "1"))
        self.assertNotIn(b"bold]", screen, "a format leaked into the status line")
        self.tmux("select-window", "-t", "@0")
        self.assertIsNotNone(self.wait_for(lambda: self.state("@1")[1] == ""))
        screen = self.terminal.redraw()
        self.assertEqual(self.alerts_on_screen(screen)[-2:], [(GOLD, "a:1"), (GOLD, "a:2")])
        self.assertEqual(self.tab_on_screen(screen), (BLUE, "0"))

    def test_staying_in_the_window_drops_its_alert(self) -> None:
        self.alert("@1")
        self.tmux("select-window", "-t", "@1")
        entered = time.monotonic()
        self.assertIsNotNone(self.wait_for(lambda: self.state("@1")[1].isdigit()))
        started = int(self.state("@1")[1])
        self.assertTrue(self.state("@1")[0].isdigit(), "dropped as soon as the visit started")
        self.assertIsNotNone(self.wait_for(lambda: self.state("@1")[0] == ""))
        stayed = time.monotonic() - entered
        removed = time.time_ns() // 1_000_000
        visit_ms = removed - started
        self.assertGreaterEqual(visit_ms, 1400, f"visit lasted {visit_ms} ms (select returned {stayed:.2f} s "
                                              f"before the alert was gone)")
        self.assertLess(visit_ms, 4000, f"visit took {visit_ms} ms to expire")
        self.assertEqual(self.tmux("display", "-p", "#{E:#{@agent_alert_bar}}"), "")

    def test_leaving_before_the_dwell_keeps_the_alert(self) -> None:
        self.alert("@1")
        self.tmux("select-window", "-t", "@1")
        self.assertIsNotNone(self.wait_for(lambda: self.state("@1")[1].isdigit()))
        self.tmux("select-window", "-t", "@0")
        self.assertIsNotNone(self.wait_for(lambda: self.state("@1")[1] == ""))
        time.sleep(2.5)  # past the wake-up the visit scheduled
        self.assertTrue(self.state("@1")[0].isdigit(), "the cancelled visit dropped the alert")

    def test_the_terminal_getting_the_focus_starts_a_visit(self) -> None:
        """An alert that arrives while its window is on screen is not a visit, and neither is losing the focus:
        you haven't looked at it yet."""
        self.alert("@0")
        time.sleep(0.4)
        self.assertEqual(self.state("@0")[1], "")
        self.terminal.type(b"\x1b[O")  # the terminal reports losing the focus
        time.sleep(0.5)
        self.assertEqual(self.state("@0")[1], "")
        self.terminal.type(b"\x1b[I")  # the terminal reports focus
        self.assertIsNotNone(self.wait_for(lambda: self.state("@0")[1].isdigit()))

    def test_oldest_lands_on_the_oldest_alert_and_starts_its_visit(self) -> None:
        """Alt+Shift+Up goes to the oldest pending alert; that window is on screen now, so its alert is visited."""
        self.alert("@1")
        time.sleep(0.05)
        self.alert("@2")
        client = self.tmux("list-clients", "-F", "#{client_name}")
        result = subprocess.run([str(AGENT_NOTIFY), "oldest", client], env=self.env, capture_output=True, text=True,
                                timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNotNone(self.wait_for(lambda: self.state("@1")[1].isdigit()))
        self.assertEqual(self.tmux("display", "-p", "-c", client, "#{window_id}"), "@1")


if __name__ == "__main__":
    unittest.main()
