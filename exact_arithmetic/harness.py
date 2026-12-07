"""Small result recorder shared by all check modules."""
import time


class Recorder:
    def __init__(self, section):
        self.section = section
        self.rows = []

    def check(self, test, result, category, passed, detail="", skipped=False):
        self.rows.append(dict(section=self.section, test=test, result=result, category=category,
                              passed=bool(passed), skipped=bool(skipped), detail=str(detail)))
        return passed


def timed(fn):
    t0 = time.time()
    out = fn()
    return out, time.time() - t0
