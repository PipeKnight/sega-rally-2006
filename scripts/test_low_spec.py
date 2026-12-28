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
    def test_sdl_timing_does_not_disable_async_submit(self):
        for scale in ("low-spec", "4"):
            env = self.launch(scale, presentation="sdl")
            self.assertEqual(env["PS2_GPU_SUBMIT_THREAD"], "1")
            self.assertNotIn("PS2_HITCH_LOG", env)
            self.assertEqual(env["PS2_SDL_TIMING"], "1")
        env = self.launch("low-spec", presentation=None)
        self.assertNotIn("PS2_HITCH_LOG", env)
        self.assertEqual(env["PS2_SDL_TIMING"], "1")
        debug = self.launch("low-spec", presentation=None, overrides={"PS2_HITCH_LOG": "75"})
        self.assertEqual(debug["PS2_HITCH_LOG"], "75")
        self.assertNotIn("PS2_SDL_TIMING", debug)
        self.assertEqual(self.launch("low-spec", presentation=None, cpus=2)["PS2_HITCH_LOG"], "250")

    def test_submit_budget(self):
        key = "PS2_GPU_SUBMIT_THREAD"
        def mode(scale="low-spec", presentation=None, **kw):
            return self.launch(scale, presentation=presentation, **kw).get(key)
        for n in (4, 8, 16):
            self.assertEqual(mode(cpus=n), "1")
        for n in (1, 2, 3):
            self.assertIsNone(mode(cpus=n))
        self.assertEqual(mode(overrides={key: "0"}), "0")
        self.assertIsNone(mode(overrides={"PS2_GPU_BACKEND": "dx12"}, presentation="sdl"))
        self.assertIsNone(mode("low-spec-single"))
        self.assertIsNone(mode(presentation="standard"))
        self.assertIsNone(mode(headless=True))
        self.assertIsNone(mode("auto"))

    def launch(self, scale, size=None, fullscreen=False, headless=False, cpus=8, overrides=None,
               presentation="standard", last_log="", vsync="auto"):
        module = runpy.run_path(str(Path(__file__).with_name("Run-PreparedWindows.py")))
        module["launch"].__globals__["available_processors"] = lambda: cpus
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            if last_log:
                (folder / "logs").mkdir()
                (folder / "logs/runner-01.stderr.log").write_text(last_log)
            slot = "local-runner"
            build = folder / "build" / f"native-{slot}"
            build.mkdir(parents=True)
            (build / ".sr06-ready").write_text(module["RUNNER_REVISION"])
            (build / "ps2run.exe").touch()
            (build / "SDL2.dll").touch()
            compiler = folder / "portable/llvm-mingw/bin/clang++.exe"
            compiler.parent.mkdir(parents=True)
            compiler.touch()
            compiler.with_name("libwinpthread-1.dll").write_bytes(b"fixture")
            args = SimpleNamespace(SetupDirectory=folder, DataDirectory=folder, ToolsDirectory=None,
                                   RenderScale=scale, WindowSize=size, Fullscreen=fullscreen, VSync=vsync,
                                   Headless=headless, Presentation=presentation, ControllerLayout=None,
                                   NoSave=True, FrameLimit=0, Widescreen=False, WideCamera=False)
            identity = dict(serial="TEST-00000", version="1.00", video="NTSC")
            with patch.dict(os.environ, overrides or {}, clear=True), patch("builtins.print"), patch.object(
                    subprocess, "run", return_value=SimpleNamespace(returncode=0)) as run:
                self.assertEqual(module["launch"](args, folder / "game.iso", folder, identity, slot), 0)
                return run.call_args.kwargs["env"]

    def test_only_retry_visible_legacy_sdl_present(self):
        log = ("[window] SDL driver direct3d, vsync flag 0\n"
               "[hitch] SDL upload 0.3 ms, draw 0.2 ms, present 17823.5 ms, window flags 0x2024\n")
        auto = lambda text, **kw: self.launch("low-spec", presentation=None, last_log=text, **kw)
        self.assertEqual(auto(log)["SDL_RENDER_DRIVER"], "direct3d11")
        self.assertEqual(auto(log, overrides={"SDL_RENDER_DRIVER": "opengl"})["SDL_RENDER_DRIVER"], "opengl")
        for sample in (log.replace("17823", "999"), log.replace("2024", "2064"),
                       log.replace("direct3d", "direct3d11"), log.replace("present", "readback")):
            self.assertNotIn("SDL_RENDER_DRIVER", auto(sample))
        self.assertNotIn("SDL_RENDER_DRIVER", self.launch("low-spec", presentation="sdl", last_log=log))
        self.assertNotIn("SDL_RENDER_DRIVER", auto(log, headless=True))

    def test_low_spec_first_display_and_fallback(self):
        def driver(scale="low-spec", **kw):
            return self.launch(scale, presentation=None, **kw).get("SDL_RENDER_DRIVER")
        self.assertEqual(driver(cpus=4), "direct3d11")
        self.assertIsNone(driver(cpus=2))
        self.assertIsNone(driver("low-spec-single"))
        self.assertIsNone(driver("1"))
        self.assertEqual(driver(overrides={"SDL_RENDER_DRIVER": "opengl"}), "opengl")
        log = ("[window] SDL driver direct3d11, vsync flag 0\n"
               "[hitch] SDL upload 0.3 ms, draw 0.2 ms, present 1100.0 ms, window flags 0x2024\n")
        self.assertIsNone(driver(last_log=log))
        self.assertEqual(driver(last_log=log.replace("2024", "2064")), "direct3d11")

    def test_vulkan_recovery_honors_user_settings(self):
        log = ("[gpu] graphics API: Vulkan\n[window] presenting through WebGPU\n"
               "[video] render 1x 512x480\n"
               "[present] submitting and presenting a picture took 15748 ms (slow 1)\n")
        for scale in ("1", "low-spec", "low-spec-single", None):
            env = self.launch(scale, presentation=None, last_log=log, vsync="on")
            self.assertEqual(env["PS2_SDL_RENDERER"], "1")
            self.assertEqual(env["SDL_RENDER_VSYNC"], "1")
        for scale in ("auto", "2", "3", "4"):
            self.assertNotIn("PS2_SDL_RENDERER", self.launch(scale, presentation=None, last_log=log))
        self.assertNotIn("PS2_SDL_RENDERER", self.launch("1", last_log=log))
        for args in (dict(headless=True), dict(overrides={"PS2_GPU_BACKEND": "dx12"})):
            self.assertNotIn("PS2_SDL_RENDERER", self.launch("1", presentation=None, last_log=log, **args))
        for other in ("Vulkan", "WebGPU", "render 1x", "15748"):
            clean = log.replace(other, "999")
            self.assertNotIn("PS2_SDL_RENDERER", self.launch("1", presentation=None, last_log=clean))

    def test_first_low_spec_launch_bypasses_vulkan_surface(self):
        for scale in ("low-spec", "low-spec-single"):
            for backend in ("", "vulkan"):
                env = self.launch(scale, presentation=None, overrides={"PS2_GPU_BACKEND": backend},
                                  vsync="off")
                self.assertEqual(env["PS2_SDL_RENDERER"], "1")
                self.assertEqual(env["SDL_RENDER_VSYNC"], "0")
            for opts in (dict(headless=True), dict(overrides={"PS2_GPU_BACKEND": "dx12"})):
                self.assertNotIn("PS2_SDL_RENDERER", self.launch(scale, presentation=None, **opts))
            self.assertNotIn("PS2_SDL_RENDERER", self.launch(scale, presentation="standard"))
            self.assertEqual(self.launch(scale, presentation=None, overrides={"PS2_SDL_RENDERER": "0"})
                             ["PS2_SDL_RENDERER"], "0")
        self.assertNotIn("PS2_SDL_RENDERER", self.launch("1", presentation=None))

    def test_vulkan_recovery_history(self):
        recover = runpy.run_path(str(Path(__file__).with_name("Run-PreparedWindows.py")))["recover_vulkan"]
        header = ("[gpu] graphics API: Vulkan (asked for by PS2_GPU_BACKEND)\n"
                  "[window] presenting through WebGPU\n[video] render 1x 512x480\n")
        delay = "[present] getting the next screen picture: status SuccessOptimal after 12001 ms (problem 1)\n"
        env = {"PS2_GPU_BACKEND": "Vulkan"}
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            old = folder / "runner-00.stderr.log"
            old.write_text(header + "other\n" * 100000 + delay, encoding="utf-16")
            self.assertTrue(recover(folder, env, "1"))
            self.assertFalse(recover(folder, {}, "1"))
            fresh = folder / "runner-01.stderr.log"
            fresh.write_text(header)
            self.assertFalse(recover(folder, env, "1"))
            for n in range(1, 9):
                (folder / f"runner-{n:02}.stderr.log").write_text("[window] presenting through SDL\n")
                self.assertEqual(recover(folder, env, "1"), n < 8)

    def test_sdl_arcade_worker_at_native_scale(self):
        for scale in (None, "1"):
            env = self.launch(scale, cpus=20, presentation="sdl")
            self.assertEqual(env["PS2_NO_VU_THREAD"], "1")
            self.assertNotIn("PS2_ONE_THREAD", env)
        for scale in ("auto", "2", "3", "4"):
            self.assertNotIn("PS2_NO_VU_THREAD", self.launch(scale, presentation="sdl"))
        self.assertNotIn("PS2_GPU_SUBMIT_THREAD", self.launch("1", presentation="sdl", cpus=20))
        self.assertNotIn("PS2_NO_VU_THREAD", self.launch("1", presentation="sdl", headless=True))
        self.assertEqual(self.launch("1", presentation="sdl",
                                     overrides={"PS2_NO_VU_THREAD": "0"})["PS2_NO_VU_THREAD"], "0")

    def test_arcade_worker_on_small_cpu_sets(self):
        for count in (1, 2, 3, 4):
            for scale in ("1", None):
                env = self.launch(scale, cpus=count)
                self.assertEqual(env["PS2_NO_VU_THREAD"], "1")
                self.assertNotIn("PS2_ONE_THREAD", env)
                self.assertNotIn("PS2_WINDOW_SIZE", env)
        self.assertNotIn("PS2_NO_VU_THREAD", self.launch("1", cpus=0))
        for scale in ("auto", "2", "3", "4"):
            self.assertNotIn("PS2_NO_VU_THREAD", self.launch(scale, cpus=1))
        self.assertNotIn("PS2_NO_VU_THREAD", self.launch("1", cpus=1, headless=True))
        env = self.launch("1", cpus=1, overrides={"PS2_NO_VU_THREAD": "0"})
        self.assertEqual(env["PS2_NO_VU_THREAD"], "0")

    def test_native_vulkan_worker_budget(self):
        submit, vu = "PS2_GPU_SUBMIT_THREAD", "PS2_NO_VU_THREAD"
        for scale in ("1", None):
            for count in (4, 5, 8, 20):
                env = self.launch(scale, cpus=count)
                self.assertEqual((env.get(submit), env.get(vu)), ("1", "1"))
            for count in (0, 1, 2, 3):
                self.assertNotIn(submit, self.launch(scale, cpus=count))
        for override in ({submit: "0"}, {submit: "2"}, {vu: "0"}, {"PS2_EARLY_FIFO": "0"},
                         {"PS2_ONE_THREAD": "1"}, {"PS2_GPU_BACKEND": "dx12"}):
            env = self.launch("1", overrides=override)
            for key in (submit, vu):
                self.assertEqual(env.get(key), override.get(key), override)
        self.assertNotIn(submit, self.launch("1", headless=True))
        self.assertNotIn(submit, self.launch("2"))

    @unittest.skipUnless(os.name == "nt", "Windows affinity probe")
    def test_powershell_vu_worker_and_prepared_count(self):
        import sys
        path = Path(__file__).with_name("Run-Windows.ps1")
        text = path.read_text(encoding="utf-8-sig")
        keep = text.split("& $environment -Quiet -Keep", 1)[1].split("$env:GIT_CEILING_DIRECTORIES", 1)[0]
        self.assertIn("'PS2_NO_VU_THREAD'", keep)
        self.assertIn("'PS2_ONE_THREAD'", keep)
        self.assertIn("'PS2_AUTO_SCALE'", keep)
        start = text.index("    # Match the prepared launcher")
        guard = text[start:text.index("    if ($ControllerLayout)", start)]
        command = r"""
$ErrorActionPreference = 'Stop'
$self = [Diagnostics.Process]::GetCurrentProcess()
$allowed = $self.ProcessorAffinity.ToInt64()
$self.ProcessorAffinity = [IntPtr]($allowed -band (-$allowed))
$Headless = $false
$parallelSubmit = $false
$env:PS2_SCALE = '1'
$env:PS2_AUTO_SCALE = '0'
$env:PS2_NO_VU_THREAD = $null
$env:PS2_GPU_BACKEND = 'vulkan'
$env:PS2_GPU_SUBMIT_THREAD = $null
$env:PS2_ONE_THREAD = $null
$env:PS2_EARLY_FIFO = $null
$env:PS2_SDL_RENDERER = $null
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
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$env:PS2_AUTO_SCALE = '0'
$mask = 0L
$remaining = $allowed
for ($n = 1; $n -le 5 -and $remaining; $n++) {
    $lowest = $remaining -band (-$remaining)
    $mask = $mask -bor $lowest
    $remaining = $remaining -bxor $lowest
    $self.ProcessorAffinity = [IntPtr]$mask
    $env:PS2_NO_VU_THREAD = $null
    $env:PS2_GPU_SUBMIT_THREAD = $null
    Test-WorkerSelection
    if ($env:PS2_NO_VU_THREAD -ne '1') { throw "VU budget $n" }
    if (($env:PS2_GPU_SUBMIT_THREAD -eq '1') -ne ($n -ge 4)) { throw "Submit budget $n" }
    $env:PS2_NO_VU_THREAD = '0'
    $env:PS2_GPU_SUBMIT_THREAD = $null
    Test-WorkerSelection
    if ($env:PS2_GPU_SUBMIT_THREAD -or $env:PS2_NO_VU_THREAD -ne '0') { throw "Override $n" }
}
exit 0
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
        for scale in ("auto", "1", "2", "3", "4", "6", "8"):
            env = self.launch(scale)
            self.assertEqual(env.get("PS2_NO_VU_THREAD"), "1" if scale == "1" else None)
            for key in ("PS2_ONE_THREAD", "PS2_HW_CHECK_THREADS"):
                self.assertNotIn(key, env)
            self.assertEqual(env["PS2_SCALE"], "2" if scale == "auto" else scale)
