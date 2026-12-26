"""Bound transient sensor skew while stationary."""
import sys
import time


class Skew(RuntimeError):
    def __init__(self, now, stamps):
        self.now = now
        ages = {k: round((now-v)/1e6, 1) for k,v in stamps.items()}
        super().__init__(f"Unsynchronized sensors age_ms={ages}")


def synchronized(snapshot, halt, spin, clock=time.monotonic):
    try:
        return snapshot()
    except Skew as first:
        deadline = clock()+1.0
        previous = first.now
        failure = first
        halt()
        print("SYNC HOLD", first, file=sys.stderr, flush=True)
    while clock() < deadline:
        spin(.04)
        try:
            result = snapshot()
        except Skew as exc:
            if exc.now < previous:
                raise RuntimeError("Clock rollback during hold")
            previous, failure = exc.now, exc
            continue
        if result[2] < previous:
            raise RuntimeError("Clock rollback during hold")
        if result[2] > previous and clock() < deadline:
            print("SYNC recovered", file=sys.stderr, flush=True)
            return result
    raise RuntimeError(f"SYNC timeout: {failure}")
