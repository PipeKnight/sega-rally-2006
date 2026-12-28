import io
import json
import struct
import unittest
from pathlib import Path
from test_runner_slot import disc


class Image:
    def __init__(self, serial):
        program = serial.replace("-", "_")
        self.program = program[:-2] + "." + program[-2:]
        self.file = io.BytesIO()
        self.entries = {}
        self.add("SYSTEM.CNF", f"BOOT2 = cdrom0:\\{self.program};1\r\nVER=1.07\r\n".encode())
        elf = bytearray(52)
        elf[:7] = b"\x7fELF\x01\x01\x01"
        struct.pack_into("<HH", elf, 16, 2, 8)
        self.add(self.program, elf)
        for archive in disc.ARCHIVES:
            self.add(archive, b"fixture")

    def add(self, name, data):
        sector = len(self.entries) + 1
        self.entries[name] = (name, None, sector, len(data))
        self.file.seek(sector * 2048)
        self.file.write(data)
        self.size = self.file.tell()

    def files(self):
        return list(self.entries.values())


class Identification(unittest.TestCase):
    def test_profile_agrees_with_inspector(self):
        profile = Path(__file__).resolve().parents[1] / "recomplauncher.json"
        ids = json.loads(profile.read_text(encoding="utf-8"))["inputs"][0]["check"]["ids"]
        self.assertEqual(set(ids), disc.RETAIL_SERIALS)
        for serial in ids:
            with self.subTest(serial=serial):
                identity, _ = disc.inspect(Image(serial))
                self.assertEqual(identity["serial"], serial)
                self.assertEqual(identity["version"], "1.07")
                self.assertEqual(identity["video"], "PAL" if serial.startswith("SLES") else "NTSC")

    def test_play_opens_the_game(self):
        # --direct skips our disc picker. RecompLauncher counts this as Straight to Game.
        profile = Path(__file__).resolve().parents[1] / "recomplauncher.json"
        start = json.loads(profile.read_text(encoding="utf-8"))["start"]
        self.assertEqual(start["opens"], "game")
        self.assertIn("--direct", start["args"])

    def test_a_cut_image_is_refused_and_one_without_its_padding_is_not(self):
        image = Image("SLPM-66212")
        image.add("MOV/LAST.DAT", b"film" * 2048)
        disc.inspect(image)
        image.size -= 1
        with self.assertRaisesRegex(ValueError, "incomplete.*MOV/LAST.DAT"):
            disc.inspect(image)
        image = Image("SLPM-66212")
        image.add("DUMMY.BIN", bytes(8192))
        image.size -= 8192
        disc.inspect(image)

    def test_repack_with_changed_resources_and_sector_order(self):
        serial = sorted(disc.RETAIL_SERIALS)[0]
        image = Image(serial)
        identity, elf = disc.inspect(image)
        for name in reversed(disc.ARCHIVES):
            del image.entries[name]
        image.add("EXTRA.DAT", b"additional data")
        for name in reversed(disc.ARCHIVES):
            image.add(name, b"changed resources")
        self.assertEqual(disc.inspect(image), (identity, elf))

    def test_wrong_game(self):
        with self.assertRaises(ValueError):
            disc.inspect(Image("SLUS-00000"))

    def test_missing_data_or_boot(self):
        for name in (*disc.ARCHIVES, "SYSTEM.CNF"):
            image = Image(sorted(disc.RETAIL_SERIALS)[0])
            del image.entries[name]
            with self.assertRaises(ValueError):
                disc.inspect(image)

    def test_wrong_architecture(self):
        image = Image(sorted(disc.RETAIL_SERIALS)[0])
        image.file.seek(2048 * image.entries[image.program][2] + 18)
        image.file.write(b"\x03\x00")
        with self.assertRaises(ValueError):
            disc.inspect(image)

    def test_truncated_archive(self):
        image = Image(sorted(disc.RETAIL_SERIALS)[0])
        image.size -= 1
        with self.assertRaises(ValueError):
            disc.inspect(image)


if __name__ == "__main__":
    unittest.main()
