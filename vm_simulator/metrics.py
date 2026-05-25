class MetricsCalculator:
    @staticmethod
    def summary(result):
        efficiency = round((result.hit_ratio * 100) - (result.fault_ratio * 20), 2)
        return {
            "Algorithm": result.algorithm,
            "References": len(result.references),
            "Faults": result.faults,
            "Hits": result.hits,
            "Hit Ratio": f"{result.hit_ratio:.2%}",
            "Fault Ratio": f"{result.fault_ratio:.2%}",
            "Efficiency": efficiency,
        }
