"""Compile the native depth read guard from an already patched backend."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile


def fixture(backend):
    source = (backend / "runtime/src/gs/gpu/gpu.cpp").read_text(encoding="utf-8")

    def section(start):
        i = source.index(start)
        return source[i:source.index("\n}", i) + 2]

    start = source.index("    const bool independent =", source.index("bool download_async("))
    guard = source[start:source.index(";", start) + 1]
    return HARNESS.replace("@range@", section("struct Range {")).replace(
        "@pages@", section("Range pages(")).replace("@command@", section("struct Command {")).replace(
        "@sprite@", section("bool independent_sprite(")).replace(
        "@depth@", section("bool independent_depth_read(")).replace("@guard@", guard)


HARNESS = r"""
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <vector>

constexpr unsigned kPrimWords = 28, kSetupWords = 40;
enum Pipeline { kRaster, kSnapshot, kLoadClut, kUpload, kDisplay };
void page_size(unsigned p, unsigned &x, unsigned &y) {
    assert(p <= 1);
    x = 64;
    y = 32;
}
@range@;
@pages@
@command@;
struct { std::array<unsigned, 56> words; unsigned begin; } g_shapes{};
std::vector<std::array<unsigned, 16>> g_param_records(2);
std::vector<unsigned> g_arena(80);
std::vector<Command> g_commands;
@sprite@
@depth@

bool combine = true, depth_probe = true, g_early_fifo = true, g_fifo_intel = true;
bool g_live = false, g_profile_out = false;
unsigned g_scale = 1;
struct { bool configured; } g_bench{};
namespace post {
    bool g_blit_pending = false;
    struct { bool enc; } deferred{true};
}
namespace hw {
    bool active = false;
    bool enabled() { return active; }
}
bool eligible(std::uint32_t offset = 192 * 8192, std::uint32_t bytes = 8192) {
@guard@
    return independent;
}

int main() {
    auto &s = g_arena;
    auto &p = g_shapes.words;
    g_commands = {{kRaster, 1, 1, 0}, {kSnapshot, 1, 1, 0}, {kRaster, 1, 1, 1}};
    g_param_records[1][1] = kPrimWords;
    g_param_records[1][2] = kSetupWords;
    g_shapes.begin = 2 * kPrimWords;
    for (unsigned i : {0u, kSetupWords}) {
        s[i] = 64u | 512u;
        s[i + 2] = 8;
        s[i + 3] = 1;
        s[i + 7] = 1u << 4;
    }
    for (unsigned i : {0u, kPrimWords}) {
        p[i + 1] = 1;
        p[i + 3] = 511u | (239u << 16);
    }
    assert(eligible());
    for (bool *flag : {&combine, &depth_probe, &g_early_fifo, &g_fifo_intel, &g_live,
                       &hw::active, &g_bench.configured, &g_profile_out, &post::g_blit_pending,
                       &post::deferred.enc}) {
        *flag = !*flag;
        assert(!eligible());
        *flag = !*flag;
    }
    for (unsigned ate = 0; ate < 2; ++ate)
        for (unsigned atst = 0; atst < 8; ++atst)
            for (unsigned fail = 0; fail < 4; ++fail) {
                s[40] = (s[40] & ~64u) | (ate << 6);
                s[47] = atst | (fail << 4);
                assert(eligible() == (ate && !atst && (fail == 1 || fail == 3)));
            }
    s[47] = 16;
    // The rectangle covers eight pages across and eight down.
    for (unsigned base = 0; base < 512; ++base) {
        s[41] = base * 32;
        assert(eligible() == (base + 64 <= 192 || (base > 192 && base + 64 <= 512)));
    }
    s[41] = 0;
    assert(!eligible(0, 8192));
    assert(!eligible(524287, 2));
    assert(eligible(524288, 8192));
    assert(!eligible(0xFFFFFFFEu, 8192));
    assert(!eligible(1572864, 0));
    auto reject = [](unsigned &ref, unsigned v) {
        unsigned old = ref;
        ref = v;
        assert(!eligible());
        ref = old;
    };
    reject(g_scale, 2);
    reject(p[0], 1);
    reject(p[1], 0);
    reject(p[3], 512);
    reject(p[31], 2048u << 16);
    reject(s[1], 7);
    reject(s[2], 0);
    reject(s[3], 2);
    reject(g_shapes.begin, 55);
    reject(g_shapes.begin, 84);
    reject(g_param_records[1][1], 0);
    reject(g_param_records[1][2], 41);
    reject(g_commands[2].param, 2);
    for (auto op : {kDisplay, kLoadClut, kUpload}) {
        g_commands[1].pipeline = op;
        assert(!eligible());
    }
    g_commands.clear();
    assert(!eligible());
}
"""

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", type=Path)
    parser.add_argument("--compiler", default=os.environ.get("CXX", "c++"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        src = Path(folder) / "independent.cpp"
        src.write_text(fixture(args.backend), encoding="utf-8")
        exe = src.with_suffix(".exe" if os.name == "nt" else ".out")
        subprocess.run([args.compiler, "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror",
                        *(["-static"] if os.name == "nt" else []), str(src), "-o", str(exe)], check=True)
        subprocess.run([exe], check=True, timeout=15)
        print("PASS depth read guards, 64 alpha modes, 512 frame bases and command order")
