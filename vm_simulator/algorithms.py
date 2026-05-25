from .models import SimulationResult, SimulationStep


class PageReplacementAlgorithm:
    name = "Base"

    def run(self, references, frame_count):
        raise NotImplementedError

    @staticmethod
    def _empty_frames(frame_count):
        return [None] * frame_count

    @staticmethod
    def _frame_text(frames):
        return [("-" if page is None else page) for page in frames]


class FIFOAlgorithm(PageReplacementAlgorithm):
    name = "FIFO"

    def run(self, references, frame_count):
        frames = self._empty_frames(frame_count)
        queue = []
        steps, faults, hits = [], 0, 0
        for index, page in enumerate(references, 1):
            victim = "-"
            if page in frames:
                hits += 1
                status = "HIT"
                note = "Page already resident."
            else:
                faults += 1
                status = "FAULT"
                if None in frames:
                    slot = frames.index(None)
                    frames[slot] = page
                    queue.append(page)
                    note = f"Loaded page {page} into free frame {slot}."
                else:
                    victim = queue.pop(0)
                    slot = frames.index(victim)
                    frames[slot] = page
                    queue.append(page)
                    note = f"Replaced oldest page {victim}."
            steps.append(SimulationStep(index, page, self._frame_text(frames), status, victim, "-", " -> ".join(map(str, queue)), "-", "-", note))
        return SimulationResult(self.name, references, frame_count, steps, faults, hits)


class LRUAlgorithm(PageReplacementAlgorithm):
    name = "LRU"

    def run(self, references, frame_count):
        frames = self._empty_frames(frame_count)
        recent = {}
        steps, faults, hits = [], 0, 0
        for index, page in enumerate(references, 1):
            victim = "-"
            if page in frames:
                hits += 1
                status = "HIT"
                note = "Updated recent-use timestamp."
            else:
                faults += 1
                status = "FAULT"
                if None in frames:
                    slot = frames.index(None)
                    frames[slot] = page
                    note = f"Loaded page {page} into free frame {slot}."
                else:
                    victim = min((p for p in frames if p is not None), key=lambda p: recent.get(p, -1))
                    slot = frames.index(victim)
                    frames[slot] = page
                    recent.pop(victim, None)
                    note = f"Replaced least recently used page {victim}."
            recent[page] = index
            tracking = ", ".join(f"{p}:{recent[p]}" for p in sorted(recent, key=recent.get))
            steps.append(SimulationStep(index, page, self._frame_text(frames), status, victim, "-", "-", "-", tracking, note))
        return SimulationResult(self.name, references, frame_count, steps, faults, hits)


class OptimalAlgorithm(PageReplacementAlgorithm):
    name = "Optimal"

    def run(self, references, frame_count):
        frames = self._empty_frames(frame_count)
        steps, faults, hits = [], 0, 0
        for index, page in enumerate(references, 1):
            victim = "-"
            hint = "-"
            if page in frames:
                hits += 1
                status = "HIT"
                note = "Page already resident."
            else:
                faults += 1
                status = "FAULT"
                if None in frames:
                    slot = frames.index(None)
                    frames[slot] = page
                    note = f"Loaded page {page} into free frame {slot}."
                else:
                    future = references[index:]
                    distances = {}
                    for candidate in frames:
                        distances[candidate] = future.index(candidate) if candidate in future else float("inf")
                    victim = max(distances, key=distances.get)
                    slot = frames.index(victim)
                    frames[slot] = page
                    readable = {k: ("never" if v == float("inf") else v + 1) for k, v in distances.items()}
                    hint = ", ".join(f"{k}:{v}" for k, v in readable.items())
                    note = f"Replaced page {victim}; farthest next use."
            steps.append(SimulationStep(index, page, self._frame_text(frames), status, victim, "-", "-", "-", hint, note))
        return SimulationResult(self.name, references, frame_count, steps, faults, hits)


class SecondChanceAlgorithm(PageReplacementAlgorithm):
    name = "Second Chance"

    def run(self, references, frame_count):
        frames = self._empty_frames(frame_count)
        ref_bits = [0] * frame_count
        pointer = 0
        steps, faults, hits = [], 0, 0
        for index, page in enumerate(references, 1):
            victim = "-"
            note = ""
            if page in frames:
                hits += 1
                status = "HIT"
                ref_bits[frames.index(page)] = 1
                note = f"Set reference bit for page {page}."
            else:
                faults += 1
                status = "FAULT"
                if None in frames:
                    slot = frames.index(None)
                    frames[slot] = page
                    ref_bits[slot] = 1
                    pointer = (slot + 1) % frame_count
                    note = f"Loaded page {page}; clock pointer advanced."
                else:
                    scans = []
                    while True:
                        scans.append(f"F{pointer}:{frames[pointer]}/B{ref_bits[pointer]}")
                        if ref_bits[pointer] == 0:
                            victim = frames[pointer]
                            frames[pointer] = page
                            ref_bits[pointer] = 1
                            pointer = (pointer + 1) % frame_count
                            note = "Clock scan " + " | ".join(scans)
                            break
                        ref_bits[pointer] = 0
                        pointer = (pointer + 1) % frame_count
            bits = ", ".join(f"{frames[i] if frames[i] is not None else '-'}:{ref_bits[i]}" for i in range(frame_count))
            steps.append(SimulationStep(index, page, self._frame_text(frames), status, victim, str(pointer), "-", bits, "-", note))
        return SimulationResult(self.name, references, frame_count, steps, faults, hits)
