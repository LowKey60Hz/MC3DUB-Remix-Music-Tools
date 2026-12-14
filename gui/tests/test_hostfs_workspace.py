"""HostFS integration checks using disposable game/project directories."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
GUI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GUI))
import hostfs_workspace as hostfs
from music_library import export_library, import_library
from workspace_cleanup import clear_workspace


@unittest.skipUnless(os.name == 'nt', 'Windows junction adapter')
class HostFSTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.project = self.base / 'Music Tools'
        self.game = self.base / 'HostFS Game'
        self.project.mkdir(); self.game.mkdir()
        elf = b'fixture ELF'
        self.digest = hashlib.sha256(elf).hexdigest()
        (self.game / 'SLUS-21355.ELF').write_bytes(elf)
        self.profiles = patch.dict(hostfs.PROFILES, {self.digest: 'Fixture HostFS'})
        self.profiles.start(); self.addCleanup(self.profiles.stop)
        for name in ('supporting_tools', 'Custom Music/1_Dancehall', 'Loading Music'):
            (self.project / name).mkdir(parents=True)
        (self.project / 'supporting_tools/MC3_Profile_108S.py').touch()
        for name in ('mcstrings02.strtbl', 'mcstrings08.strtbl'):
            path = self.game / 'assets/fonts' / name
            path.parent.mkdir(exist_ok=True, parents=True); path.write_bytes(b'metadata')
        for slot in range(1, 19):
            path = self.game / f'assets/audio/loadscreen/{slot}.raw'
            path.parent.mkdir(exist_ok=True, parents=True); path.write_bytes(b'\x00\x00')
        for genre in ('Dancehall', 'Drum_N_Bass', 'HipHop', 'Instrumental', 'Rock', 'Techno', 'Win_Lose'):
            (self.game / 'assets/audio/streams/music' / genre).mkdir(parents=True)
        for city in ('atlanta', 'detroit', 'sd', 'tokyo'):
            for name in (f'{city}.play', 'raceeditor.play', 'frontend.play', 'garage.play',
                         'dance_hall_race_music.play', 'drums_bass_race_music.play',
                         'rap_race_music.play', 'pop_race_music.play', 'techno_race_music.play'):
                path = self.game / f'assets/tune/audio/playlist/city/{city}/music' / name
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_text('num_songs: 1\nmusic\\HipHop\\Fixture\n')
        (self.game / 'assets/audio/streams/music/HipHop/Fixture.rsm').write_bytes(b'original audio')

    def open(self):
        return hostfs.open_hostfs(self.game, self.project)[0]

    def test_paths_write_to_host_and_share_staging_without_touching_elf(self):
        root = self.open()
        (root / 'ASSETS/audio/loadscreen/1.raw').write_bytes(b'new loading')
        (root / 'STREAMS/Music/HipHop/New.rsm').write_bytes(b'new song')
        (root / 'Custom Music/1_Dancehall/Artist - Title.mp3').write_bytes(b'staged')
        self.assertEqual((self.game / 'assets/audio/loadscreen/1.raw').read_bytes(), b'new loading')
        self.assertEqual((self.game / 'assets/audio/streams/music/HipHop/New.rsm').read_bytes(), b'new song')
        self.assertTrue((self.project / 'Custom Music/1_Dancehall/Artist - Title.mp3').is_file())
        self.assertEqual((self.game / 'SLUS-21355.ELF').read_bytes(), b'fixture ELF')
        self.assertFalse((root / 'ISO_FILES').exists())
        self.assertEqual(root, self.open())

    def test_unknown_and_incomplete_game_rejected(self):
        (self.game / 'SLUS-21355.ELF').write_bytes(b'unknown')
        with self.assertRaisesRegex(ValueError, 'not a recognized'):
            self.open()
        (self.game / 'SLUS-21355.ELF').write_bytes(b'fixture ELF')
        (self.game / 'assets/audio/loadscreen/18.raw').unlink()
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            self.open()

    def test_different_games_have_separate_processing_history(self):
        root = self.open()
        (root / 'support_logs').mkdir()
        (root / 'support_logs/history.json').write_text('first game')
        other = self.base / 'Other Game'
        import shutil
        shutil.copytree(self.game, other)
        other_root, _, _ = hostfs.open_hostfs(other, self.project)
        self.assertNotEqual(root, other_root)
        self.assertFalse((other_root / 'support_logs/history.json').exists())

    def test_adapter_cannot_replace_existing_paths(self):
        root = self.open()
        (root / 'Loading Music').rmdir()  # Unlink junction only.
        (root / 'Loading Music').mkdir()
        with self.assertRaisesRegex(ValueError, 'Unexpected adapter path'):
            self.open()

    def test_iso_cleanup_does_not_reach_hostfs_adapter(self):
        root = self.open()
        (self.project / 'support_logs').mkdir()
        source = self.base / 'source.iso'; source.write_bytes(b'ISO')
        clear_workspace(self.project, source)
        self.assertTrue((root / 'ASSETS/fonts/mcstrings02.strtbl').is_file())
        with self.assertRaises(ValueError):
            clear_workspace(root, source)

    def test_shared_library_roundtrip_uses_real_project_root(self):
        root = self.open()
        audio = root / 'Custom Music/1_Dancehall/Artist - Title.mp3'
        audio.write_bytes(b'staged audio')
        archive = self.base / 'library.zip'
        result = export_library(self.project, archive, clear_exported=True)
        self.assertEqual(result['cleared'], 1)
        self.assertFalse(audio.exists())
        import_library(self.project, archive)
        self.assertEqual(audio.read_bytes(), b'staged audio')

    def test_subprocess_playlist_engine_updates_real_host_files(self):
        root = self.open()
        (root / 'Custom Music/1_Dancehall/Artist - Title.mp3').write_bytes(b'source')
        (root / 'STREAMS/Music/Dancehall/Artist-Title.rsm').write_bytes(b'RSM' * 1024)
        script = GUI.parent / 'supporting_tools/register_song_playlists.py'
        result = subprocess.run([sys.executable, str(script), str(root), '--yes'],
                                input='y\n', capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        playlist = self.game / 'assets/tune/audio/playlist/city/sd/music/sd.play'
        self.assertIn('music\\Dancehall\\Artist-Title', playlist.read_text())

    def test_title_and_loading_conversion_through_adapter(self):
        import json
        import shutil
        import wave
        root = self.open()
        for name in ('audio_processor.py', 'rstm_build.py', 'ps_adpcm_encoder.py',
                     'convert_loading_raw.py', 'update_title_theme.py'):
            shutil.copy2(GUI.parent / 'supporting_tools' / name,
                         self.project / 'supporting_tools' / name)
        staged = self.project / 'Custom Music/3_Theme Song'
        staged.mkdir()
        source = staged / 'Artist - Theme.wav'
        with wave.open(str(source), 'wb') as audio:
            audio.setnchannels(2); audio.setsampwidth(2); audio.setframerate(32000)
            audio.writeframes(b'\x00\x00\x00\x00' * 16000)
        result = subprocess.run([sys.executable, str(root / 'supporting_tools/update_title_theme.py'),
                                 str(root)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.game / 'assets/audio/streams/music/HipHop/Artist-Theme.rsm').is_file())
        playlist = self.game / 'assets/tune/audio/playlist/city/sd/music/frontend.play'
        self.assertIn('music\\HipHop\\Artist-Theme', playlist.read_text())
        shutil.copy2(source, root / 'Loading Music/Loop.wav')
        config = root / 'loading.json'
        config.write_text(json.dumps({'assignments': [{'slot': 1, 'source': 'Loop.wav'}]}))
        untouched = (self.game / 'assets/audio/loadscreen/2.raw').read_bytes()
        result = subprocess.run([sys.executable, str(GUI / 'loading_apply.py'), str(root), str(config)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.game / 'assets/audio/loadscreen/1.raw').stat().st_size, 24000)
        self.assertEqual((self.game / 'assets/audio/loadscreen/2.raw').read_bytes(), untouched)
        self.assertEqual((self.game / 'SLUS-21355.ELF').read_bytes(), b'fixture ELF')

    def test_gui_switches_modes_and_blocks_iso_mutations(self):
        import main as gui
        app = gui.QApplication.instance() or gui.QApplication([])
        with patch.object(gui, 'ROOT', self.project), \
                patch.object(gui.Window, 'start_auto_validation'), \
                patch.object(gui.Window, 'request_capacity_estimate'), \
                patch.object(gui.QFileDialog, 'getExistingDirectory', return_value=str(self.game)):
            window = gui.Window()
            self.assertTrue(window.iso_source_card.isHidden())
            self.assertTrue(window.hostfs_workspace_card.isHidden())
            window.choose_workspace_mode('iso')
            self.assertFalse(window.iso_source_card.isHidden())
            self.assertFalse(window.iso_extraction_card.isHidden())
            self.assertTrue(window.hostfs_workspace_card.isHidden())
            window.choose_workspace_mode('hostfs')
            self.assertTrue(window.iso_source_card.isHidden())
            self.assertTrue(window.iso_extraction_card.isHidden())
            self.assertFalse(window.hostfs_workspace_card.isHidden())
            self.assertEqual(window.root, self.project)
            window.select_hostfs()
            self.assertEqual(window.hostfs_folder, self.game)
            self.assertTrue(window.profile_verified)
            self.assertFalse(window.build_button.isEnabled())
            self.assertFalse(window.nav[7].isEnabled())
            self.assertTrue(window.nav[7].isHidden())
            previous_page = window.stack.currentIndex()
            window.navigate(7)
            self.assertEqual(window.stack.currentIndex(), previous_page)
            window.music_library_unlock()
            self.assertFalse(window.nav[7].isEnabled())
            self.assertTrue(window.nav[7].isHidden())
            self.assertFalse(window.browse_iso.isEnabled())
            self.assertFalse(window.run_extraction.isEnabled())
            window.begin_build(); window.begin_extraction()
            self.assertIsNone(window.build_process)
            self.assertIsNone(window.extractor)
            self.assertEqual(window.source.text(), 'HostFS folder:\n' + str(self.game))
            (self.game / 'SLUS-21355.ELF').write_bytes(b'changed')
            with patch.object(gui.QMessageBox, 'warning'):
                self.assertFalse(window.hostfs_edit_ready())
            window.choose_workspace_mode('iso')
            self.assertIsNone(window.hostfs_folder)
            self.assertTrue(window.hostfs_workspace_card.isHidden())
            self.assertFalse(window.iso_source_card.isHidden())
            self.assertTrue(window.nav[7].isEnabled())
            self.assertFalse(window.nav[7].isHidden())
            self.assertEqual(window.root, self.project)
            self.assertTrue(window.browse_iso.isEnabled())
            window.capacity_timer.stop(); window.close(); window.deleteLater()
            app.processEvents()


if __name__ == '__main__':
    unittest.main()
