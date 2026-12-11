"""Tests for agent-notify, the Claude transcript watcher and the opencode-notifier configuration."""

import contextlib
import fcntl
import io
import json
import os
import pty
import select
import subprocess
import sys
import tempfile
import termios
import textwrap
import time
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tools_management"))

import post_install  # noqa: E402  # pyright: ignore[reportMissingImports]  (path added above)

BIN = REPO_ROOT / "stow-packages/local-bin/.local/bin"
AGENT_NOTIFY = BIN / "agent-notify"

# A stand-in for tmux: answers list-panes / list-clients / display from files and list-windows from its options,
# keeps options per target (like tmux: "set -w -t @3 @opt VALUE" is what "show -wqv -t @3 @opt" returns, a target
# of "" is a global option) and logs every call.
FAKE_TMUX = textwrap.dedent(
    """\
    #!/usr/bin/env python3
    import json, os, re, sys, time
    d = os.environ["FAKE_TMUX_DIR"]
    args = sys.argv[1:]
    name = args[0] if args else ""
    rest = args[1:]
    with open(os.path.join(d, "calls.log"), "a") as log:
        log.write(" ".join(args) + "\\n")
    path = os.path.join(d, "options.json")
    options = json.load(open(path)) if os.path.exists(path) else {}
    target = rest[rest.index("-t") + 1] if "-t" in rest else ""
    option = next((a for i, a in enumerate(rest) if a.startswith("@") and (not i or rest[i - 1] != "-t")), "")
    key = target + ":" + option
    # A test can hold the first matching call here (a marker is created), so it can overlap two commands and
    # release them later. Only the first matching call pauses.
    pause = os.environ.get("FAKE_TMUX_PAUSE", "")
    if pause:
        trigger = os.path.join(d, "paused_" + pause)
        go = os.path.join(d, "go_" + pause)
        matching = (pause == "windows" and name == "list-windows") or (
            pause == "seen" and name == "set" and option == "@agent_alert_seen" and "-u" not in rest)
        if matching and not os.path.exists(trigger):
            open(trigger, "w").close()
            while not os.path.exists(go):
                time.sleep(0.05)
    if name == "set" and option:
        if "-u" in rest:
            options.pop(key, None)
        else:
            options[key] = rest[rest.index(option) + 1]
        with open(path, "w") as f:
            json.dump(options, f)
    if name == "show" and option:
        sys.stdout.write(options.get(key, "") + "\\n")
    if name == "list-windows":
        windows = open(os.path.join(d, "windows")).read().split()
        fields = re.findall(r"#\\{([^}]*)\\}", rest[rest.index("-F") + 1])
        for window in windows:
            values = [window if f == "window_id" else options.get(window + ":" + f, "" if f.startswith("@") else "0")
                      for f in fields]
            sys.stdout.write("\\t".join(values) + "\\n")
    if name in ("list-panes", "list-clients", "display") and os.path.exists(os.path.join(d, name)):
        sys.stdout.write(open(os.path.join(d, name)).read())
    """
)


def read_pty(master, timeout=1.0) -> bytes:
    out = b""
    while select.select([master], [], [], timeout)[0]:
        out += os.read(master, 1024)
        timeout = 0.2
    return out


class FakeTmux:
    def __init__(self, tmp: Path):
        self.dir = tmp
        (tmp / "bin").mkdir()
        tmux = tmp / "bin/tmux"
        tmux.write_text(FAKE_TMUX)
        tmux.chmod(0o755)
        (tmp / "windows").write_text("")
        self.env = {
            **os.environ,
            "FAKE_TMUX_DIR": str(tmp),
            "XDG_STATE_HOME": str(tmp),
            "XDG_RUNTIME_DIR": str(tmp),
            "PATH": f"{tmp / 'bin'}:{os.environ['PATH']}",
        }

    def answer(self, name: str, rows: list[list[str]]) -> None:
        (self.dir / name).write_text("".join("\t".join(r) + "\n" for r in rows))

    def calls(self) -> str:
        log = self.dir / "calls.log"
        return log.read_text() if log.exists() else ""

    def _options(self) -> dict:
        path = self.dir / "options.json"
        return json.loads(path.read_text()) if path.exists() else {}

    def windows(self, *ids: str) -> None:
        (self.dir / "windows").write_text(" ".join(ids))

    def set(self, target: str, option: str, value: str) -> None:
        """Sets an option the way tmux holds it (target "" for a global option)."""
        options = self._options()
        options[f"{target}:{option}"] = value
        (self.dir / "options.json").write_text(json.dumps(options))

    def get(self, target: str, option: str) -> str:
        return self._options().get(f"{target}:{option}", "")


def own_terminal(slave: int):
    def setup() -> None:
        os.setsid()
        fcntl.ioctl(slave, termios.TIOCSCTTY, 0)

    return setup


class EmitTest(unittest.TestCase):
    """`agent-notify emit` notifies every tmux client unless you are watching that agent."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmux = FakeTmux(Path(self._tmp.name))
        self.agent_master, self.agent_slave = pty.openpty()  # the agent's terminal (a tmux pane)
        self.client_master, self.client_slave = pty.openpty()  # the terminal tmux runs in
        self.tmux.answer("list-panes", [[os.ttyname(self.agent_slave), "%1", "opencode", "/project", ""]])
        self.tmux.windows("@3")
        self.agents: list[subprocess.Popen] = []
        self.extra_fds: list[int] = []
        self.agent = self.start_agent(self.agent_slave)

    def tearDown(self) -> None:
        for agent in self.agents:
            agent.kill()
            agent.wait()
        for fd in (self.agent_master, self.agent_slave, self.client_master, self.client_slave, *self.extra_fds):
            os.close(fd)
        self._tmp.cleanup()

    def start_agent(self, slave: int) -> subprocess.Popen:
        """A stand-in agent process whose controlling terminal is `slave`."""
        agent = subprocess.Popen(
            ["sleep", "60"], stdin=slave, preexec_fn=own_terminal(slave),
        )
        self.agents.append(agent)
        return agent

    def new_pty(self) -> tuple[int, int]:
        master, slave = pty.openpty()
        self.extra_fds += [master, slave]
        return master, slave

    def emit(self, pane_active="1", client_flags="attached,focused,UTF-8", client_window="@3",
             term="xterm-256color", event="done", agent=None, env=None, pid=None,
             source="claude", project=None, title=None):
        self.tmux.answer("display", [["@3", pane_active, "work:3"]])
        self.tmux.answer("list-clients", [[os.ttyname(self.client_slave), term, client_flags, client_window, "work"]])
        args = [str(AGENT_NOTIFY), "emit", "--source", source, "--event", event,
                "--pid", str(pid if pid is not None else (agent or self.agent).pid)]
        if project is not None:
            args += ["--project", project]
        if title is not None:
            args += ["--title", title]
        result = subprocess.run(
            args, env={**self.tmux.env, **(env or {})}, capture_output=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return read_pty(self.client_master, 0.5)

    def sync(self, window="@3", flags="attached,focused,UTF-8") -> None:
        """Runs the hook after putting `window` on screen of the terminal tmux runs in."""
        tty = os.ttyname(self.client_slave)
        self.tmux.answer("list-clients", [[tty, "xterm-256color", flags, window, "work"]])
        result = subprocess.run([str(AGENT_NOTIFY), "sync", tty], env=self.tmux.env, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_watching_the_agent_starts_a_silent_green_visit(self) -> None:
        self.assertEqual(self.emit(), b"")
        self.assertTrue(self.tmux.get("@3", "@agent_alert").isdigit())
        self.assertTrue(self.tmux.get("@3", "@agent_alert_seen").isdigit())
        self.assertIn("user|@3", self.tmux.get("", "@agent_alert_bar"))
        self.assertRegex(self.tmux.calls(), r"(?m)^run-shell -b sleep 1\.5; \S*agent-notify sync$")

    def test_leaving_the_watched_window_keeps_the_silent_alert_gold(self) -> None:
        self.emit()
        self.assertTrue(self.tmux.get("@3", "@agent_alert").isdigit())
        self.sync(window="@1")
        self.assertTrue(self.tmux.get("@3", "@agent_alert").isdigit())
        self.assertEqual(self.tmux.get("@3", "@agent_alert_seen"), "")
        self.assertIn("user|@3", self.tmux.get("", "@agent_alert_bar"))

    def test_staying_in_the_watched_window_drops_the_silent_alert(self) -> None:
        self.emit()
        self.assertTrue(self.tmux.get("@3", "@agent_alert").isdigit())
        self.tmux.set("@3", "@agent_alert_seen", str(time.time_ns() // 1_000_000 - 1600))
        self.sync()
        self.assertEqual(self.tmux.get("@3", "@agent_alert"), "")
        self.assertEqual(self.tmux.get("@3", "@agent_alert_seen"), "")

    def test_a_new_watched_alert_restarts_the_visit_at_the_end_of_the_queue(self) -> None:
        self.tmux.set("@2", "@agent_alert", str(time.time_ns() // 1_000_000 - 1000))
        self.assertEqual(self.emit(event="permission"), b"")
        first_seen = self.tmux.get("@3", "@agent_alert_seen")
        self.assertTrue(first_seen.isdigit())
        self.tmux.set("@3", "@agent_alert_seen", str(time.time_ns() // 1_000_000 - 500))
        self.assertEqual(self.emit(event="done"), b"")
        self.assertNotEqual(self.tmux.get("@3", "@agent_alert_seen"), first_seen)
        self.assertTrue(self.tmux.get("@3", "@agent_alert_seen").isdigit())
        self.assertGreater(int(self.tmux.get("@3", "@agent_alert")), int(self.tmux.get("@2", "@agent_alert")))

    def test_unfocused_terminal_rings_and_marks_the_window(self) -> None:
        self.assertEqual(self.emit(client_flags="attached,UTF-8"), b"\x07")
        self.assertIn("set -w -t @3 @agent_alert 1", self.tmux.calls())
        self.assertEqual(self.tmux.get("@3", "@agent_alert_seen"), "")

    def test_other_window_on_screen_rings(self) -> None:
        self.assertEqual(self.emit(client_window="@1"), b"\x07")
        self.assertEqual(self.tmux.get("@3", "@agent_alert_seen"), "")

    def test_inactive_pane_of_the_window_on_screen_rings(self) -> None:
        self.assertEqual(self.emit(pane_active="0"), b"\x07")
        self.assertEqual(self.tmux.get("@3", "@agent_alert_seen"), "")

    def test_ghostty_gets_an_osc9_notification(self) -> None:
        out = self.emit(client_window="@1", term="xterm-ghostty")
        self.assertEqual(out, b"\x1b]9;claude \xc2\xb7 work:3: done\x1b\\\x07")

    def test_same_event_of_the_same_agent_notifies_once(self) -> None:
        self.assertEqual(self.emit(client_window="@1", event="permission"), b"\x07")
        self.assertEqual(self.emit(client_window="@1", event="permission"), b"")
        self.assertEqual(self.emit(client_window="@1", event="done"), b"\x07")

    def test_agents_sharing_a_pane_dont_hide_each_other(self) -> None:
        """Two Neovim :terminals (two ptys) shown in the same tmux pane."""
        _, other_slave = self.new_pty()
        other = self.start_agent(other_slave)
        self.tmux.answer("list-panes", [[os.ttyname(self.agent_slave), "%1", "opencode", "/project", ""],
                                        [os.ttyname(other_slave), "%1", "opencode", "/project", ""]])
        self.assertEqual(self.emit(client_window="@1"), b"\x07")
        self.assertEqual(self.emit(client_window="@1", agent=other), b"\x07")
        self.assertEqual(self.emit(client_window="@1"), b"")

    def test_agent_terminal_is_never_rung_inside_tmux(self) -> None:
        self.emit(client_flags="attached,UTF-8")
        self.assertEqual(read_pty(self.agent_master, 0.2), b"")

    def test_outside_tmux_rings_the_agents_terminal(self) -> None:
        self.tmux.answer("list-panes", [])
        self.emit(env={"TERM": "xterm-256color"})
        self.assertEqual(read_pty(self.agent_master), b"\x07")

    def test_a_client_without_a_terminal_uses_the_pane_in_its_env(self) -> None:
        """OpenCode's plugin runs in `opencode serve --service`, whose ancestry has no tty (pid 1 here): the
        service inherits TMUX_PANE from the shell that started the TUI, which names the pane to notify."""
        out = self.emit(pid=1, env={"TMUX_PANE": "%1"}, client_window="@1")
        self.assertEqual(out, b"\x07")
        self.assertIn("set -w -t @3 @agent_alert 1", self.tmux.calls())

    def test_a_detached_client_notifies_the_pane_of_its_project(self) -> None:
        """`opencode serve --service` is shared by every OpenCode TUI, so its TMUX_PANE names the pane of whichever
        TUI started the daemon, not the one that triggered the event. The session's project directory picks the
        right pane, and the stale TMUX_PANE is only a last resort."""
        _, elsewhere_slave = self.new_pty()
        self.tmux.answer("list-panes", [
            [os.ttyname(elsewhere_slave), "%9", "zsh", "/elsewhere", ""],
            [os.ttyname(self.agent_slave), "%1", "opencode", "/project", "OC | Other session"],
        ])
        out = self.emit(pid=1, env={"TMUX_PANE": "%9"}, source="opencode", project="/project", client_window="@1")
        self.assertEqual(out, b"\x07")
        self.assertIn("display -p -t %1", self.tmux.calls())
        self.assertNotIn("-t %9", self.tmux.calls())

    def test_an_ambiguous_project_falls_back_to_the_pane_in_its_env(self) -> None:
        """Several OpenCode TUIs in the same directory and no session title to tell them apart: keep TMUX_PANE."""
        _, other_slave = self.new_pty()
        self.tmux.answer("list-panes", [
            [os.ttyname(self.agent_slave), "%1", "opencode", "/project", "OC | First session"],
            [os.ttyname(other_slave), "%2", "opencode", "/project", "OC | Second session"],
        ])
        out = self.emit(pid=1, env={"TMUX_PANE": "%2"}, source="opencode", project="/project", client_window="@1")
        self.assertEqual(out, b"\x07")
        self.assertIn("display -p -t %2", self.tmux.calls())

    def test_a_detached_client_uses_the_session_title_for_tuis_in_the_same_project(self) -> None:
        """Two OpenCode TUIs in dotfiles: each puts its current session title on its pane ("OC | ...", truncated
        with an ellipsis). The event's session title picks the TUI that triggered it, not the daemon's TMUX_PANE."""
        _, other_slave = self.new_pty()
        self.tmux.answer("list-panes", [
            [os.ttyname(self.agent_slave), "%1", "opencode", "/project", "OC | Conversión de partituras PDF a EPUB"],
            [os.ttyname(other_slave), "%2", "opencode", "/project",
             "OC | Notificaciones de tmux en la ventana …"],
        ])
        out = self.emit(pid=1, env={"TMUX_PANE": "%1"}, source="opencode", project="/project",
                        title="Notificaciones de tmux en la ventana incorrecta", client_window="@1")
        self.assertEqual(out, b"\x07")
        self.assertIn("display -p -t %2", self.tmux.calls())
        self.assertNotIn("-t %1 ", self.tmux.calls())


class AlertHookTest(unittest.TestCase):
    """`agent-notify alert` (native bells) rings the clients on other sessions; tmux rang the others."""

    def test_rings_only_clients_on_other_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmux = FakeTmux(Path(tmp))
            same_m, same_s = pty.openpty()
            other_m, other_s = pty.openpty()
            try:
                tmux.answer("display", [["work"]])
                tmux.answer("list-clients", [
                    [os.ttyname(same_s), "xterm-256color", "attached,focused", "@3", "work"],
                    [os.ttyname(other_s), "xterm-256color", "attached,focused", "@9", "home"],
                ])
                result = subprocess.run([str(AGENT_NOTIFY), "alert", "@3"], env=tmux.env, capture_output=True,
                                        timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(read_pty(same_m, 0.3), b"")
                self.assertEqual(read_pty(other_m, 0.5), b"\x07")
            finally:
                for fd in (same_m, same_s, other_m, other_s):
                    os.close(fd)


class SyncTest(unittest.TestCase):
    """`agent-notify sync` (tmux hooks): staying in a window with a pending alert drops it; leaving first keeps it."""

    CLIENT = "/dev/pts/7"  # the terminal tmux runs in

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmux = FakeTmux(Path(self._tmp.name))
        self.tmux.windows("@1", "@2")
        self.tmux.set("@1", "@agent_alert", "500")
        self.tmux.set("@2", "@agent_alert", "900")
        self.show("@9")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def show(self, window: str, flags="attached,focused,UTF-8") -> None:
        """Puts `window` on screen of the terminal tmux runs in."""
        self.tmux.answer("list-clients", [[self.CLIENT, "xterm-256color", flags, window, "work"]])

    def sync(self, navigating=True) -> str:
        """Runs the hook, by default for a change made in the terminal; returns status-right's alerts."""
        args = [str(AGENT_NOTIFY), "sync"] + ([self.CLIENT] if navigating else [])
        result = subprocess.run(args, env=self.tmux.env, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        return self.tmux.get("", "@agent_alert_bar")

    def paused_sync(self, pause: str):
        """Starts `agent-notify sync`, held by the fake tmux at its first `pause` point (windows: list-windows;
        seen: set @agent_alert_seen). Returns (process, env, go file)."""
        env = {**self.tmux.env, "FAKE_TMUX_PAUSE": pause}
        process = subprocess.Popen([str(AGENT_NOTIFY), "sync", self.CLIENT], env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        paused = self.tmux.dir / f"paused_{pause}"
        deadline = time.monotonic() + 5
        while not paused.exists() and process.poll() is None and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertTrue(paused.exists(), f"the fake tmux never paused at {pause}")
        return process, env, self.tmux.dir / f"go_{pause}"

    def wait_for(self, process: subprocess.Popen, timeout: float) -> None:
        """Lets `process` finish, or returns after `timeout` if it is waiting for something."""
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            pass

    def finish(self, *processes: subprocess.Popen) -> None:
        for process in processes:
            _, err = process.communicate(timeout=10)
            self.assertEqual(process.returncode, 0, err)

    def test_a_sync_with_an_old_screen_does_not_start_a_visit_after_you_leave(self) -> None:
        """Overlapping hooks: a sync paused before listing windows must not later use that stale screen to start
        a visit after a newer sync has already seen the window left."""
        self.show("@1")
        process, env, go = self.paused_sync("windows")
        other = None
        try:
            self.show("@9")  # you leave the window before either sync has written anything
            other = subprocess.Popen([str(AGENT_NOTIFY), "sync", self.CLIENT], env=env,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            self.wait_for(other, 2)  # without a lock this finishes; with one it waits for the first sync
            go.touch()
            self.finish(process, other)
            self.assertEqual(self.tmux.get("@1", "@agent_alert_seen"), "")
        finally:
            go.touch()
            for running in (process, other):
                if running is not None and running.poll() is None:
                    running.kill()
                    running.wait()

    def test_a_new_alert_cancels_a_visit_that_is_being_started(self) -> None:
        """Overlapping hooks and a new alert: if the alert arrives between the visit's read and write, the visit
        must not survive it."""
        self.show("@1")
        self.tmux.answer("display", [["work"]])
        process, env, go = self.paused_sync("seen")
        other = None
        try:
            other = subprocess.Popen([str(AGENT_NOTIFY), "alert", "@1"], env=env,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            self.wait_for(other, 2)  # with a lock this waits for the visit that is starting
            go.touch()
            self.finish(process, other)
            self.assertEqual(self.tmux.get("@1", "@agent_alert_seen"), "")
        finally:
            go.touch()
            for running in (process, other):
                if running is not None and running.poll() is None:
                    running.kill()
                    running.wait()

    def test_entering_an_alert_window_starts_a_visit(self) -> None:
        self.show("@1")
        self.sync()
        self.assertTrue(self.tmux.get("@1", "@agent_alert_seen").isdigit())

    def test_a_visited_alert_goes_to_the_end_of_the_queue(self) -> None:
        self.show("@1")
        self.sync()
        self.assertGreater(int(self.tmux.get("@1", "@agent_alert")), 900)
        self.assertEqual(self.tmux.get("@2", "@agent_alert"), "900")

    def test_the_visit_is_timed(self) -> None:
        self.show("@1")
        self.sync()
        self.assertRegex(self.tmux.calls(), r"(?m)^run-shell -b sleep 1\.5; \S*agent-notify sync$")

    def test_the_bar_lists_alerts_newest_first(self) -> None:
        bar = self.sync()
        self.assertIn("user|@2", bar)
        self.assertIn("user|@1", bar)
        self.assertLess(bar.index("user|@2"), bar.index("user|@1"))

    def test_a_visited_alert_comes_first_in_the_bar(self) -> None:
        self.show("@1")
        bar = self.sync()
        self.assertLess(bar.index("user|@1"), bar.index("user|@2"))

    def visited(self, ago_ms: int) -> str:
        """The visit of @1 (the newest alert) started `ago_ms` ago; returns when."""
        started = str(time.time_ns() // 1_000_000 - ago_ms)
        self.tmux.set("@1", "@agent_alert", "1000")
        self.tmux.set("@1", "@agent_alert_seen", started)
        return started

    def test_leaving_before_the_dwell_ends_the_visit_and_keeps_the_alert(self) -> None:
        self.visited(500)
        self.sync()  # @9 is on screen
        self.assertEqual(self.tmux.get("@1", "@agent_alert_seen"), "")
        self.assertEqual(self.tmux.get("@1", "@agent_alert"), "1000")

    def test_staying_the_dwell_drops_the_alert(self) -> None:
        self.visited(1600)
        self.show("@1")
        self.sync()
        self.assertEqual(self.tmux.get("@1", "@agent_alert"), "")
        self.assertEqual(self.tmux.get("@1", "@agent_alert_seen"), "")

    def test_staying_less_than_the_dwell_keeps_the_visit(self) -> None:
        started = self.visited(500)
        self.show("@1")
        self.sync()
        self.assertEqual(self.tmux.get("@1", "@agent_alert_seen"), started)
        self.assertEqual(self.tmux.get("@1", "@agent_alert"), "1000")

    def test_a_window_on_an_unfocused_terminal_is_not_visited(self) -> None:
        self.show("@1", flags="attached,UTF-8")
        self.sync(navigating=False)
        self.assertEqual(self.tmux.get("@1", "@agent_alert_seen"), "")
        self.assertEqual(self.tmux.get("@1", "@agent_alert"), "500")

    def test_the_terminal_that_navigated_counts_as_looking(self) -> None:
        """A terminal that never reports focus would otherwise keep every alert forever."""
        self.show("@1", flags="attached,UTF-8")
        self.sync()
        self.assertTrue(self.tmux.get("@1", "@agent_alert_seen").isdigit())

    def test_a_visit_survives_the_terminal_losing_focus(self) -> None:
        started = self.visited(500)
        self.show("@1", flags="attached,UTF-8")
        self.sync(navigating=False)
        self.assertEqual(self.tmux.get("@1", "@agent_alert_seen"), started)
        self.assertEqual(self.tmux.get("@1", "@agent_alert"), "1000")

    def test_an_alert_that_arrives_during_a_visit_ends_the_visit(self) -> None:
        """The visit's wake-up would otherwise drop the new alert together with the one you saw."""
        self.visited(200)
        self.tmux.answer("display", [["work"]])
        self.tmux.answer("list-clients", [])
        result = subprocess.run([str(AGENT_NOTIFY), "alert", "@1"], env=self.tmux.env, capture_output=True,
                                timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.tmux.get("@1", "@agent_alert_seen"), "")
        self.assertEqual(self.tmux.get("@1", "@agent_alert"), "1000")

    def test_a_new_alert_shows_up_in_the_bar(self) -> None:
        self.tmux.windows("@1", "@2", "@3")
        self.tmux.answer("display", [["work"]])
        self.tmux.answer("list-clients", [])
        result = subprocess.run([str(AGENT_NOTIFY), "alert", "@3"], env=self.tmux.env, capture_output=True,
                                timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("user|@3", self.tmux.get("", "@agent_alert_bar"))

    def test_oldest_goes_to_the_next_oldest_after_a_visit(self) -> None:
        self.show("@1")
        self.sync()
        self.tmux.answer("display", [["@9"]])  # the window on screen
        result = subprocess.run([str(AGENT_NOTIFY), "oldest", self.CLIENT], env=self.tmux.env, capture_output=True,
                                timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"switch-client -c {self.CLIENT} -t @2", self.tmux.calls())


class WatcherTest(unittest.TestCase):
    def test_parses_ps_elapsed_time(self) -> None:
        watcher: dict = {"__name__": "watcher", "__file__": str(BIN / "claude_notify_watcher.py")}
        exec(compile((BIN / "claude_notify_watcher.py").read_text(), "watcher", "exec"), watcher)
        etime_seconds = watcher["etime_seconds"]
        self.assertEqual(etime_seconds("05:03"), 303)
        self.assertEqual(etime_seconds("02:00:01"), 7201)
        self.assertEqual(etime_seconds("1-00:00:10"), 86410)

    def test_finds_the_open_session_directory(self) -> None:
        watcher: dict = {"__name__": "watcher", "__file__": str(BIN / "claude_notify_watcher.py")}
        exec(compile((BIN / "claude_notify_watcher.py").read_text(), "watcher", "exec"), watcher)
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / "0a8c0f10-e323-441c-ada5-d0fa4fdf4e7a" / "tasks"
            session.mkdir(parents=True)
            fd = os.open(session, os.O_RDONLY)
            try:
                # lsof reports resolved paths (macOS: /private/var for /var), so compare real paths.
                opened = {os.path.realpath(f) for f in watcher["open_files"](os.getpid())}
                self.assertIn(os.path.realpath(session), opened)
            finally:
                os.close(fd)
            self.assertTrue(callable(watcher["log"]))
            self.assertIsNotNone(watcher["_agent_notify"], "the watcher couldn't load agent-notify")


class NotifierConfigTest(unittest.TestCase):
    def write_config(self) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {"HOME": tmp}), contextlib.redirect_stdout(io.StringIO()):
                post_install._write_notifier_config()
            path = Path(tmp) / ".config/opencode/opencode-notifier.json"
            self.assertTrue(path.is_file())
            config = json.loads(path.read_text())
            self.assertEqual(config["command"]["path"], str(Path(tmp) / ".local/bin/agent-notify"))
            return config

    def test_opencode_notifies_through_agent_notify(self) -> None:
        config = self.write_config()
        self.assertFalse(config["notification"])
        self.assertFalse(config["sound"])
        self.assertFalse(config["bell"])
        self.assertFalse(config["suppressWhenFocused"], "agent-notify, not the plugin, decides if you're watching")
        self.assertTrue(config["command"]["enabled"])
        self.assertTrue(config["showFullPath"], "agent-notify needs the full project path, not just its name")
        self.assertEqual(
            config["command"]["args"],
            ["emit", "--source", "opencode", "--event", "{event}", "--message", "{message}",
             "--project", "{projectName}", "--title", "{sessionTitle}"],
        )
        self.assertFalse(config["events"]["session_started"])
        self.assertNotIn("notificationSystem", config)

if __name__ == "__main__":
    unittest.main()
