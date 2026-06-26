from settings import *

class Time:
    def __init__(self, duration,  func= None, repeat = None, autostart = None):
        self.duration = duration
        self.active = False
        self.start_time = 0
        self.func = func
        self.repeat = repeat

        if autostart:
            self.activate()

    def activate(self):
        self.active = True
        self.start_time = pg.time.get_ticks()
    
    def __bool__(self):
        return self.active

    def deactivate(self):
        self.start_time =0
        self.active = False
        if self.repeat:
            self.activate()

    def update(self):
        if pg.time.get_ticks() - self.start_time >= self.duration :
            if self.func and self.start_time != 0 :
                self.func()
            self.deactivate()