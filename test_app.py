"""Run with python -m unittest -v"""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from study_data import StudyData
from timer import Timer
from main import PomodoroApp


class AppTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.data = StudyData(self.folder.name)
        self.now = 0
        self.timer = Timer(lambda: self.now)

    def test_pause_resume_excludes_paused_time(self):
        self.timer.start('study', 60)
        self.now = 20
        self.timer.pause()
        self.now = 200
        self.assertEqual(self.timer.seconds_left(), 40)
        self.timer.resume()
        self.now = 239
        self.assertEqual(self.timer.seconds_left(), 1)
        self.now = 240
        self.assertEqual(self.timer.seconds_left(), 0)

    def test_fractional_seconds_do_not_end_early(self):
        self.timer.start('break', 60)
        self.now = 59.99
        self.assertEqual(self.timer.seconds_left(), 1)
        self.now = 60
        self.assertEqual(self.timer.seconds_left(), 0)

    def test_invalid_settings_preserve_saved_values(self):
        self.data.save_settings(50, 10)
        for study, rest in [(0, 5), (121, 5), (25, 0), (25, 61), (1.5, 5), (True, 5)]:
            with self.assertRaises(ValueError):
                self.data.save_settings(study, rest)
        loaded = StudyData(self.folder.name)
        self.assertEqual((loaded.study_minutes, loaded.break_minutes), (50, 10))

    def test_three_sessions_survive_three_reopens(self):
        for day in range(1, 4):
            self.data.save_session({'completed_at': f'2026-11-0{day}T12:00:00', 'duration_minutes': 1})
        expected = self.data.sessions.copy()
        for _ in range(3):
            self.assertEqual(StudyData(self.folder.name).sessions, expected)

    def test_corrupt_file_is_not_overwritten(self):
        path = Path(self.folder.name) / 'study_data.json'
        path.write_text('broken data')
        with self.assertRaises(ValueError):
            StudyData(self.folder.name)
        self.assertEqual(path.read_text(), 'broken data')

    def app_without_window(self):
        app = PomodoroApp.__new__(PomodoroApp)
        app.data = self.data
        app.timer = self.timer
        app.session_minutes = 1
        app.pending_session = None
        app.message = Mock()
        app.settings_message = Mock()
        app.retry = Mock()
        app.refresh_history = Mock()
        app.lock_settings = Mock()
        return app

    def test_study_saves_once_and_break_starts_automatically(self):
        app = self.app_without_window()
        self.data.save_settings(1, 1)
        self.timer.start('study', 60)
        self.now = 60
        app.advance_timer()
        self.assertEqual(self.timer.phase, 'break')
        self.assertEqual(len(self.data.sessions), 1)
        for _ in range(10):
            app.advance_timer()
        self.assertEqual(len(self.data.sessions), 1)
        self.now = 120
        app.advance_timer()
        self.assertFalse(self.timer.active)
        self.assertEqual(self.timer.phase, 'finished')
        self.assertEqual(len(self.data.sessions), 1)

    def test_paused_timer_does_not_complete(self):
        app = self.app_without_window()
        self.timer.start('study', 60)
        self.now = 30
        self.timer.pause()
        self.now = 300
        app.advance_timer()
        self.assertEqual(self.timer.phase, 'study')
        self.assertEqual(self.data.sessions, [])

    def test_failed_history_save_can_retry_without_duplicate(self):
        app = self.app_without_window()
        self.timer.start('study', 60)
        original = self.data.save_session
        self.data.save_session = Mock(side_effect=OSError('read only'))
        self.now = 60
        app.advance_timer()
        self.assertEqual(self.timer.phase, 'break')
        self.assertIsNotNone(app.pending_session)
        self.data.save_session = original
        self.assertTrue(app.retry_save())
        self.assertTrue(app.retry_save())
        self.assertEqual(len(self.data.sessions), 1)


if __name__ == '__main__':
    unittest.main()
