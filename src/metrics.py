from dataclasses import dataclass

@dataclass
class Metrics:
    # Total number of augmenting path search attempts
    path_searches: int = 0
