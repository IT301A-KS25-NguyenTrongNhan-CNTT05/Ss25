class SimClock:
    def __init__(self):
        self.t = 0.0

    def now(self):
        return self.t

    def spend(self, seconds):
        self.t += seconds


CLOCK = SimClock()
NOISE = [0.004, 0.0, 0.001, 0.0005, 0.002]
RUNS = [0]


def load_catalog(n):
    CLOCK.spend(0.05 * n / 1000)
    return list(range(n))


def scan_catalog(catalog):
    CLOCK.spend(0.002 * len(catalog) / 1000 + NOISE[RUNS[0] % 5])
    RUNS[0] += 1


def measure(func, make_input, sizes, repeat=5, clock=None):
    if clock is None:
        import time
        clock = time.perf_counter
    rows = []
    for n in sizes:
        data = make_input(n)
        best = float("inf")
        for _ in range(repeat):
            start = clock()
            func(data)
            elapsed = clock() - start
            if elapsed < best:
                best = elapsed
        rows.append((n, best * 1000))
    return rows


def table(rows):
    lines = []
    for k, (n, ms) in enumerate(rows):
        ratio = "" if k == 0 else f" | x{ms / rows[k - 1][1]:.1f}"
        lines.append(f"{n:>5} | {ms:.3f} ms{ratio}")
    return lines


if __name__ == "__main__":
    rows = measure(scan_catalog, load_catalog, [1000, 2000, 4000, 8000], clock=CLOCK.now)
    for line in table(rows):
        print(line)