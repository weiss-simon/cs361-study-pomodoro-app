"""Read and save the app's local settings and completed sessions"""
import json
from pathlib import Path


class StudyData:
    def __init__(self, folder):
        self.path = Path(folder) / 'study_data.json'
        self.study_minutes = 25
        self.break_minutes = 5
        self.sessions = []
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding='utf-8'))
            study, rest = data['study_minutes'], data['break_minutes']
            self.validate_times(study, rest)
            sessions = data['sessions']
            if not isinstance(sessions, list):
                raise ValueError('History must be a list.')
            for entry in sessions:
                if not isinstance(entry, dict):
                    raise ValueError('Invalid history entry.')
                if not isinstance(entry.get('completed_at'), str):
                    raise ValueError('Invalid completion date.')
                if type(entry.get('duration_minutes')) is not int:
                    raise ValueError('Invalid session duration.')
            self.study_minutes, self.break_minutes = study, rest
            self.sessions = sessions

    @staticmethod
    def validate_times(study, rest):
        if type(study) is not int or not 1 <= study <= 120:
            raise ValueError('Study time must be a whole number from 1 to 120.')
        if type(rest) is not int or not 1 <= rest <= 60:
            raise ValueError('Break time must be a whole number from 1 to 60.')

    def write(self, study, rest, sessions):
        data = {'study_minutes': study, 'break_minutes': rest, 'sessions': sessions}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix('.tmp')
        temporary.write_text(json.dumps(data, indent=2), encoding='utf-8')
        temporary.replace(self.path)
        self.study_minutes, self.break_minutes = study, rest
        self.sessions = sessions

    def save_settings(self, study, rest):
        self.validate_times(study, rest)
        self.write(study, rest, self.sessions)

    def save_session(self, entry):
        self.write(self.study_minutes, self.break_minutes, self.sessions + [entry])
