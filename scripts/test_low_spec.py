"""Verify the settings the prepared launcher passes to a disposable runner."""
import os
from pathlib import Path
import runpy
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


class LowSpecTests(unittest.TestCase):
    def launch(self, scale, size=None, fullscreen=False, headless=False, cpus=8, overrides=None):
        module = runpy.run_path(str(Path(__file__).with_name("Run-PreparedWindows.py")))
        module["launch"].__globals__["available_processors"] = lambda: cpus
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            slot = "local-runner"
            build = folder / "build" / f"native-{slot}"
            build.mkdir(parents=True)
            (build / ".sr06-ready").write_text(module["RUNNER_REVISION"])
            (build / "ps2run.exe").touch()
            (build / "SDL2.dll").touch()
            compiler = folder / "portable/llvm-mingw/bin/clang++.exe"
            compiler.parent.mkdir(parents=True)
            compiler.touch()
            args = SimpleNamespace(SetupDirectory=folder, DataDirectory=folder, ToolsDirectory=None,
                                   RenderScale=scale, WindowSize=size, Fullscreen=fullscreen, VSync="auto",
                                   Headless=headless, Presentation="standard", ControllerLayout=None,
                                   NoSave=True, FrameLimit=0, Widescreen=False, WideCamera=False)
            identity = dict(serial="TEST-00000", version="1.00", video="NTSC")
            with patch.dict(os.environ, overrides or {}, clear=True), patch("builtins.print"), patch.object(
                    subprocess, "run", return_value=SimpleNamespace(returncode=0)) as run:
                self.assertEqual(module["launch"](args, folder / "game.iso", folder, identity, slot), 0)
                return run.call_args.kwargs["env"]

    def test_arcade_worker_on_small_cpu_sets(self):
        for count in (1, 2):
            for scale in ("1", None):
                env = self.launch(scale, cpus=count)
                self.assertEqual(env["PS2_NO_VU_THREAD"], "1")
                self.assertNotIn("PS2_ONE_THREAD", env)
                self.assertNotIn("PS2_WINDOW_SIZE", env)
        for count in (0, 3, 8):
            self.assertNotIn("PS2_NO_VU_THREAD", self.launch("1", cpus=count))
        for scale in ("auto", "2", "3", "4"):
            self.assertNotIn("PS2_NO_VU_THREAD", self.launch(scale, cpus=1))
        self.assertNotIn("PS2_NO_VU_THREAD", self.launch("1", cpus=1, headless=True))
        env = self.launch("1", cpus=1, overrides={"PS2_NO_VU_THREAD": "0"})
        self.assertEqual(env["PS2_NO_VU_THREAD"], "0")

    @unittest.skipUnless(os.name == "nt", "Windows affinity probe")
    def test_powershell_vu_worker_and_prepared_count(self):
        import sys
        path = Path(__file__).with_name("Run-Windows.ps1")
        text = path.read_text(encoding="utf-8-sig")
        keep = text.split("& $environment -Quiet -Keep", 1)[1].split("$env:GIT_CEILING_DIRECTORIES", 1)[0]
        self.assertIn("'PS2_NO_VU_THREAD'", keep)
        self.assertIn("'PS2_AUTO_SCALE'", keep)
        start = text.index("    # Match the prepared launcher")
        guard = text[start:text.index("    if ($ControllerLayout)", start)]
        command = r"""
$ErrorActionPreference = 'Stop'
$self = [Diagnostics.Process]::GetCurrentProcess()
$allowed = $self.ProcessorAffinity.ToInt64()
$self.ProcessorAffinity = [IntPtr]($allowed -band (-$allowed))
$Headless = $false
$env:PS2_SCALE = '1'
$env:PS2_AUTO_SCALE = '0'
$env:PS2_NO_VU_THREAD = $null
function Test-WorkerSelection {
""" + guard + r"""
}
Test-WorkerSelection
if ($env:PS2_NO_VU_THREAD -ne '1') { throw 'Single CPU' }
$env:PS2_NO_VU_THREAD = '0'
Test-WorkerSelection
if ($env:PS2_NO_VU_THREAD -ne '0') { throw 'Explicit override' }
$env:PS2_NO_VU_THREAD = $null
$env:PS2_AUTO_SCALE = '1'
Test-WorkerSelection
if ($env:PS2_NO_VU_THREAD) { throw 'Auto scale' }
& $env:PY_PROBE -B -c "import runpy,sys; assert runpy.run_path(sys.argv[1])['available_processors']()==1" $env:PREPARED
exit $LASTEXITCODE
"""
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
            env=dict(os.environ, PY_PROBE=sys.executable, PREPARED=str(path.with_name("Run-PreparedWindows.py"))),
            capture_output=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr[-500:])

    def test_worker_budget(self):
        for scale in ("low-spec", "low-spec-single"):
            env = self.launch(scale)
            self.assertEqual(env["PS2_WINDOW_SIZE"], "640x480")
            for key in ("PS2_AUTO_SCALE", "PS2_HW_CHECK_THREADS"):
                self.assertEqual(env[key], "0")
            for key in ("PS2_SCALE", "PS2_NO_VU_THREAD", "PS2_VU_LIVE_JOBS", "PS2_EE_LIVE_JOBS"):
                self.assertEqual(env[key], "1")
            self.assertEqual(env.get("PS2_ONE_THREAD"), "1" if scale.endswith("-single") else None)

    def test_other_modes(self):
        self.assertEqual(self.launch("low-spec-single", size="960x720")["PS2_WINDOW_SIZE"], "960x720")
        self.assertNotIn("PS2_WINDOW_SIZE", self.launch("low-spec-single", fullscreen=True))
        self.assertNotIn("PS2_ONE_THREAD", self.launch("low-spec-single", headless=True))
        for scale in ("auto", "1", "4"):
            env = self.launch(scale)
            for key in ("PS2_NO_VU_THREAD", "PS2_ONE_THREAD", "PS2_HW_CHECK_THREADS"):
                self.assertNotIn(key, env)
            self.assertEqual(env["PS2_SCALE"], "2" if scale == "auto" else scale)
