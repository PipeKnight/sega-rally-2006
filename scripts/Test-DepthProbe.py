"""Exercise the actual GS scheduling conditions after applying the desktop patches.

Run python scripts/Test-DepthProbe.py BACKEND [--compiler clang++].
No game, window or GPU is required.
"""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile


def fixture(backend):
    gs = (backend / "runtime/src/gs/gs.cpp").read_text(encoding="utf-8")
    gpu = (backend / "runtime/src/gs/gpu/gpu.cpp").read_text(encoding="utf-8")
    start = gs.index("const bool depth =", gs.index("void download_source("))
    classify = gs[start:gs.index("gpu::download_async(", start)]
    start = gpu.index("const bool small_read =", gpu.index("bool download_async("))
    size = gpu[start:gpu.index(";", start) + 1]
    start = gpu.index("const bool sample =", gpu.index("bool finish_download("))
    schedule = gpu[start:gpu.index(";", start) + 1]
    start = gpu.index("const bool start_early = g_fifo_window")
    submit = gpu[start:gpu.index(";", start) + 1]
    start = gpu.index("g_fifo_vulkan = info.backendType")
    adapter = gpu[start:gpu.index(";", gpu.index("g_fifo_intel =", start)) + 1]
    start = gpu.index("const bool nvidia =", gpu.index('os::env("PS2_EARLY_FIFO")'))
    policy = gpu[start:gpu.index(";", gpu.index("g_early_fifo =", start)) + 1]
    start = gpu.index("struct DeferredPresent {")
    present = gpu[start:gpu.index("}  // namespace post", start)]
    start = gpu.index("const bool delay = async && present_view")
    delay = gpu[start:gpu.index(";", start) + 1]
    start = gpu.index("g_last_depth_read = sample &&")
    predict = gpu[start:gpu.index(";", start) + 1]
    return r"""
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <string_view>

// Exercise the selection on the actual Windows adapter after fallback.
bool selected(unsigned g_vendor_id, bool vulkan, bool integrated, std::string_view early = {}) {
    constexpr int WGPUBackendType_Vulkan = 1, WGPUAdapterType_IntegratedGPU = 1;
    struct { unsigned vendorID; int backendType, adapterType; } info{g_vendor_id, vulkan, integrated};
    bool g_fifo_vulkan, g_fifo_intel, g_early_fifo;
    const bool g_dx12_compiler = !vulkan;
    @adapter@
    @policy@
    return g_early_fifo;
}

enum Format { PSMZ32, PSMZ24, PSMZ16, PSMZ16S, PSMCT32 };
bool overlap(Format spsm, unsigned w, unsigned h, unsigned bytes,
             unsigned g_scale = 1, bool g_early_fifo = true) {
    @classify@
    @size@
    struct { bool small_read; } g_pending{small_read};
    @schedule@
    return sample;
}

namespace hw {
bool active = false;
bool enabled() { return active; }
}
bool g_live = false, g_profile_out = false;
struct { bool capturing = false; } g_bench;
bool submit_batch(unsigned g_fifo_window, unsigned g_scale, unsigned count) {
    const auto g_fifo_prims = count;
    @submit@
    return start_early;
}

// Run the real handoff and fallback drain with a single-slot mock worker.
using WGPUCommandEncoder = int*;
using WGPUTextureView = int*;
using WGPUTexture = int*;
struct {
    struct {
        int *enc, *view, *texture;
        bool writes, measure, blit;
    } job;
} state, *g_state = &state;
int handles[3], jobs = 0;
bool busy = false;
void wait_job() { busy = false; }
void go() {
    assert(!busy);
    auto &j = state.job;
    assert(j.enc == handles && j.view == handles + 1 && j.texture == handles + 2);
    assert(!j.writes && !j.measure && !j.blit);
    ++jobs;
    busy = true;
}
@present@
std::uint64_t frame = 100;
std::uint64_t frame_count() { return frame; }
void check_present() {
    for (unsigned flags = 0; flags < 1024; ++flags) {
        const bool async = flags & 1, present_view = flags & 2;
        const bool allow_defer = flags & 4, g_fifo_intel = flags & 8;
        const bool sample = flags & 16;
        struct { bool ready, depth_probe; } g_pending{bool(flags & 32), bool(flags & 64)};
        struct { bool on; } g_overlay{bool(flags & 128)};
        const bool g_profile_out = flags & 256;
        const unsigned g_scale = flags & 512 ? 2 : 1;
        std::uint64_t g_last_depth_read;
        frame = 100;
        @predict@
        for (frame = 99; frame <= 102; ++frame) {
            @delay@
            assert(delay == (flags == 127 && (frame == 100 || frame == 101)));
        }
    }
    for (bool immediate : {true, false}) {
        state.job.writes = state.job.measure = state.job.blit = busy = true;
        deferred = {handles, handles + 1, handles + 2};
        int before = jobs;
        if (immediate) send_present();
        drain();  // also covers a missed prediction or a resize
        drain();
        assert(jobs == before + 1 && !busy);
        assert(!deferred.enc && !deferred.view && !deferred.texture);
    }
}

int main() {
    check_present();
    assert(selected(0x8086, true, true));
    assert(!selected(0x8086, true, true, "0"));
    assert(!selected(0x8086, false, true));
    assert(!selected(0x8086, true, false));
    assert(selected(0x10de, false, false));
    assert(selected(0x10de, true, false));
    assert(!selected(0x1002, true, true));
    assert(selected(0x1002, true, true, "1"));
    constexpr unsigned threshold = 1800;
    for (unsigned scale = 1; scale <= 8; ++scale) {
        assert(submit_batch(1, scale, threshold) == (scale <= 2));
        assert(!submit_batch(1, scale, threshold - 1));
        assert(!submit_batch(0, scale, threshold));
    }
    for (bool* blocked : {&g_live, &hw::active, &g_bench.capturing, &g_profile_out}) {
        *blocked = true;
        assert(!submit_batch(1, 2, threshold));
        *blocked = false;
    }
    // At 512 pixels per row a 4x4 Z24 read can cross X, Y, or both.
    for (unsigned y = 0; y < 32; ++y) {
        for (unsigned x = 0; x < 64; ++x) {
            unsigned bytes = 8192 * (1 + (x + 3) / 64 + 8 * ((y + 3) / 32));
            for (int kind = PSMZ32; kind <= PSMZ16S; ++kind) {
                auto depth = static_cast<Format>(kind);
                assert(overlap(depth, 4, 4, bytes));
                assert(overlap(depth, 4, 4, bytes, 2));
                assert(!overlap(depth, 4, 4, bytes, 2, false));
                for (unsigned scale = 3; scale <= 8; ++scale)
                    assert(!overlap(depth, 4, 4, bytes, scale));
                assert(!overlap(depth, 4, 4, bytes, 1, false));
            }
            // Preserve the original single-page policy for other reads.
            assert(overlap(PSMCT32, 4, 4, bytes) == (bytes == 8192));
            assert(overlap(PSMZ24, 5, 4, bytes) == (bytes == 8192));
            assert(overlap(PSMZ24, 4, 5, bytes) == (bytes == 8192));
        }
    }
}
""".replace("@classify@", classify).replace("@size@", size).replace(
        "@schedule@", schedule).replace("@submit@", submit).replace(
        "@present@", present).replace("@delay@", delay).replace("@predict@", predict).replace(
        "@adapter@", adapter).replace("@policy@", policy)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", type=Path)
    parser.add_argument("--compiler", default=os.environ.get("CXX", "c++"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "probe.cpp"
        src.write_text(fixture(args.backend), encoding="utf-8")
        exe = src.with_suffix(".exe" if os.name == "nt" else ".out")
        subprocess.run([args.compiler, "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror",
                        *(["-static"] if os.name == "nt" else []), str(src), "-o", str(exe)], check=True)
        subprocess.run([exe], check=True, timeout=15)
        print("PASS 2048 origins, four depth formats, color, size, scale, deferred presentation and disable controls")


if __name__ == "__main__":
    main()
