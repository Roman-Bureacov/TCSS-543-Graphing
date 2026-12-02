from dataclasses import dataclass


@dataclass
class AlgorithmMetrics:
    # Total number of edges examined during path searches
    edge_examinations: int = 0

    # Number of successful flow augmentations
    augmentations: int = 0

    # Total number of augmenting path search attempts
    path_searches: int = 0