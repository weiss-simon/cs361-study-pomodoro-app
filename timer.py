"""Countdown logic"""
import math
import time


class Timer:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.phase = 'ready'
        self.paused = False
        self.remaining = 0
        self.deadline = 0

    @property
    def active(self):
        return self.phase in ('study', 'break')

    def start(self, phase, seconds):
        self.phase = phase
        self.remaining = seconds
        self.deadline = self.clock() + seconds
        self.paused = False

    def seconds_left(self):
        if self.active and not self.paused:
            self.remaining = max(0, self.deadline - self.clock())
        return math.ceil(self.remaining)

    def pause(self):
        if self.active and not self.paused:
            self.seconds_left()
            self.paused = True

    def resume(self):
        if self.active and self.paused:
            self.deadline = self.clock() + self.remaining
            self.paused = False

    def finish(self):
        self.phase = 'finished'
        self.remaining = 0
        self.paused = False
