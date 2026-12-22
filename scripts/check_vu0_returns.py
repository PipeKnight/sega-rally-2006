"""Exercise BAL, SQRT, JR and both delay slots with a local vurecomp build."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile


def fixture(directory, call):
    nop = 0x8000033C
    upper = 0x000002FF
    # Return to the E instruction at byte 16. Include both call and JR delay slots.
    pairs = [(call, upper), (nop, upper), (nop, upper | 0x40000000),
             (nop, upper), (0x801003BD, upper), (0x48007800, upper), (nop, upper)]
    data = bytearray(4096)
    key = 0xCBF29CE484222325
    for i, (lo, hi) in enumerate(pairs):
        struct.pack_into('<II', data, i*8, lo, hi)
        for value in struct.pack('<III', i*8, lo, hi):
            key = ((key ^ value) * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    (directory / f'{key:016X}_0000.bin').write_bytes(data)


def check(tool):
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        for name, call in [('local', 0x420F0003), ('indirect', 0x4A0F0800)]:
            folder = base / name
            folder.mkdir()
            out = folder / 'output'
            out.mkdir()
            fixture(folder, call)
            result = subprocess.run([tool, '-', out, '--vu0-dir', folder],
                                    capture_output=True, text=True, check=True)
            generated = ''.join(f.read_text() for f in out.glob('vu1_*.cpp'))
            if name == 'local':
                assert 'case 16u:' in generated and 'vu::vu0_restart' in generated and 'vu::sqrt' in generated, result.stderr
            else:
                assert 'case 16u:' not in generated
            print(name, 'OK')


if __name__ == '__main__':
    check(sys.argv[1])
