from .algorithms import FIFOAlgorithm, LRUAlgorithm, OptimalAlgorithm, SecondChanceAlgorithm


class PageReplacementEngine:
    def __init__(self):
        self.algorithms = {
            "FIFO": FIFOAlgorithm(),
            "LRU": LRUAlgorithm(),
            "Optimal": OptimalAlgorithm(),
            "Second Chance": SecondChanceAlgorithm(),
        }

    def run(self, algorithm, references, frame_count):
        if algorithm not in self.algorithms:
            raise ValueError(f"Unsupported algorithm selection: {algorithm}")
        return self.algorithms[algorithm].run(references, frame_count)

    def run_all(self, references, frame_count):
        return {name: algo.run(references, frame_count) for name, algo in self.algorithms.items()}

    def faults_by_frame_count(self, references, max_frames):
        frame_values = list(range(1, max_frames + 1))
        output = {name: [] for name in self.algorithms}
        for frame_count in frame_values:
            for name, algorithm in self.algorithms.items():
                output[name].append(algorithm.run(references, frame_count).faults)
        return frame_values, output
