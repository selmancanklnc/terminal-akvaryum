"""Standard-library tests: run with `python -m unittest` on macOS, Windows and Linux."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from terminal_akvaryum import cli, oynatici, paket, sahneler, terminal  # noqa: E402


def _kare(satir: int, sutun: int, glyph: int = 65, ink=(10, 20, 30), paper=(0, 0, 0)) -> bytes:
    cells = satir * sutun
    return bytes([glyph]) * cells + bytes(ink) * cells + bytes(paper) * cells


class PaketTesti(unittest.TestCase):
    def test_should_round_trip_frames_when_written_and_read(self):
        frames = [_kare(2, 3, 65 + i) for i in range(4)]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "deneme.akv"
            self.assertEqual(paket.yaz(path, "deneme", 12, 2, 3, frames), 4)
            sahne = paket.oku(path.read_bytes())
            self.assertEqual(paket.baslik(path)["kare_sayisi"], 4)
        self.assertEqual((sahne.kimlik, sahne.fps, sahne.satir, sahne.sutun), ("deneme", 12, 2, 3))
        self.assertEqual(sahne.kareler, tuple(frames))
        glyphs, ink, paper = sahne.katmanlar(1)
        self.assertEqual((glyphs, ink[:3], len(paper)), (b"BBBBBB", bytes((10, 20, 30)), 18))

    def test_should_reject_frame_when_size_is_wrong(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            paket.yaz(Path(tmp) / "x.akv", "x", 12, 2, 3, [b"kisa"])

    def test_should_reject_data_when_magic_is_missing(self):
        with self.assertRaises(ValueError):
            paket.oku(b"PNG!rest")


class YerlesimTesti(unittest.TestCase):
    sahne = paket.Sahne("deneme", 24, 40, 80, (_kare(40, 80),))

    def test_should_fill_whole_window_when_mode_is_default(self):
        yer = oynatici.Yerlesim(self.sahne, 271, 62)
        self.assertEqual((yer.genislik, yer.yukseklik, yer.sol, yer.ust), (271, 61, 0, 0))
        self.assertFalse(yer.kucuk or yer.sikisik)

    def test_should_center_without_stretching_when_aspect_is_kept(self):
        yer = oynatici.Yerlesim(self.sahne, 200, 61, oynatici.ORANLI)
        self.assertEqual((yer.genislik, yer.yukseklik), (80, 40))
        self.assertEqual((yer.sol, yer.ust), (60, 10))
        self.assertTrue(yer.kucuk)

    def test_should_keep_aspect_ratio_when_terminal_is_smaller(self):
        yer = oynatici.Yerlesim(self.sahne, 80, 21, oynatici.ORANLI)
        self.assertEqual((yer.genislik, yer.yukseklik), (40, 20))
        self.assertTrue(yer.sikisik)

    def test_should_fill_one_dimension_when_upscaling(self):
        yer = oynatici.Yerlesim(self.sahne, 400, 81, oynatici.BUYUT)
        self.assertEqual((yer.genislik, yer.yukseklik), (160, 80))


class EkranTesti(unittest.TestCase):
    def _ekran(self):
        out = io.StringIO()
        ekran = oynatici.Ekran(out)
        return ekran, out

    def test_should_send_nothing_when_frame_is_unchanged(self):
        frame = _kare(3, 4)
        sahne = paket.Sahne("d", 24, 3, 4, (frame, frame))
        ekran, out = self._ekran()
        with mock.patch.object(terminal, "boyut", return_value=(4, 4)):
            ekran.ciz(sahne, 0, oynatici.ORANLI)
            out.truncate(0)
            out.seek(0)
            ekran.ciz(sahne, 1, oynatici.ORANLI)
        self.assertEqual(out.getvalue(), "")

    def test_should_redraw_only_changed_cell_when_one_glyph_changes(self):
        first = bytearray(_kare(3, 4))
        second = bytearray(first)
        second[5] = ord("Z")  # row 1, column 1
        sahne = paket.Sahne("d", 24, 3, 4, (bytes(first), bytes(second)))
        ekran, out = self._ekran()
        with mock.patch.object(terminal, "boyut", return_value=(4, 4)):
            ekran.ciz(sahne, 0, oynatici.ORANLI)
            out.truncate(0)
            out.seek(0)
            ekran.ciz(sahne, 1, oynatici.ORANLI)
        sent = out.getvalue()
        self.assertTrue(sent.startswith("\x1b[2;2H"))
        self.assertEqual(sent.count("Z"), 1)
        self.assertNotIn("A", sent)

    def test_should_restore_terminal_when_closed(self):
        ekran, out = self._ekran()
        ekran.ac()
        ekran.kapat()
        self.assertTrue(out.getvalue().endswith("\x1b[?25h\x1b[?1049l"))


class KlavyeTesti(unittest.TestCase):
    def test_should_map_arrows_and_letters_when_parsing_unix_input(self):
        self.assertEqual(terminal._unix_tuslari("\x1b[C\x1b[D q"),
                         [terminal.SAG, terminal.SOL, terminal.BOSLUK, terminal.CIKIS])

    def test_should_ignore_other_escape_sequences_when_parsing(self):
        self.assertEqual(terminal._unix_tuslari("\x1b[Ax"), [])


class SahneTesti(unittest.TestCase):
    def test_should_ship_every_catalogue_scene_when_installed(self):
        self.assertEqual([b.kimlik for b in sahneler.mevcut()], [b.kimlik for b in sahneler.KATALOG])

    def test_should_have_valid_headers_when_packs_are_read(self):
        from importlib import resources

        folder = resources.files("terminal_akvaryum") / "veri"
        for bilgi in sahneler.mevcut():
            with (folder / f"{bilgi.kimlik}.akv").open("rb") as f:
                header = paket.baslik(f)
            self.assertEqual(header["kimlik"], bilgi.kimlik)
            self.assertGreater(header["kare_sayisi"], 0)
            self.assertEqual(header["kare_boyutu"], header["satir"] * header["sutun"] * 7)

    def test_should_find_scene_when_given_number_or_id(self):
        self.assertEqual(sahneler.bul("3").kimlik, "kopekbaligi")
        self.assertEqual(sahneler.bul(" Kopekbaligi ").numara, 3)
        self.assertIsNone(sahneler.bul("yok"))


class CliTesti(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        key = "APPDATA" if terminal.WINDOWS else "XDG_CONFIG_HOME"
        self.env = mock.patch.dict(os.environ, {key: self.tmp.name})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def _calistir(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = cli.main(list(args))
            except SystemExit as exit_:
                code = exit_.code
        return code, out.getvalue(), err.getvalue()

    def test_should_save_favorite_when_scene_is_chosen(self):
        code, out, _ = self._calistir("sec", "4")
        self.assertEqual(code, 0)
        self.assertIn("Nilüfer", out)
        self.assertEqual(cli.ayarlari_oku()["favori"], "nilufer")
        _, listing, _ = self._calistir("liste")
        self.assertIn("★ 4", listing)

    def test_should_fail_with_hint_when_scene_is_unknown(self):
        code, _, err = self._calistir("balina")
        self.assertEqual(code, 2)
        self.assertIn("terminal-akvaryum -h", err)

    def test_should_refuse_playback_when_output_is_not_a_terminal(self):
        code, _, err = self._calistir("1")
        self.assertEqual(code, 1)
        self.assertIn("terminal penceresinde", err)

    def test_should_keep_everything_when_uninstall_is_declined(self):
        cli.ayarlari_yaz({"favori": "kus"})
        with mock.patch("builtins.input", return_value="h"), mock.patch.object(cli.subprocess, "run") as run:
            code, out, _ = self._calistir("kaldir")
        self.assertEqual(code, 0)
        self.assertIn("hiçbir şey silinmedi", out)
        run.assert_not_called()
        self.assertTrue(cli.ayar_dosyasi().is_file())


if __name__ == "__main__":
    unittest.main()
