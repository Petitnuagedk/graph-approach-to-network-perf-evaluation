"""Memory-bounded MPC frame-pool indexing.

This module keeps the exact seeded edge-sampling and NetworkX shortest-path
semantics of YaDyGaGa's MPC generator, but discards each sampled graph after
indexing it. Only compact status/path indexes are retained; selected graphs can
be regenerated later from the same seed.
"""
from __future__ import annotations

from array import array
from collections import defaultdict
import random
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

import networkx as nx

Pair = Tuple[int, int]
Status = Tuple[bool, ...]


class CompactMPCFramePool:
    """Compact index equivalent for MPC selection and selected-frame replay."""

    def __init__(self, base_graph: nx.Graph, pairs: Sequence[Pair], trials: int,
                 p_edge: float, seed: Optional[int], progress_callback=None,
                 progress_every: int = 1000):
        self.nodes = tuple(base_graph.nodes())
        self.edges = tuple(base_graph.edges())
        self.pairs = list(pairs)
        self.trials = trials
        self.p_edge = p_edge
        self.seed = seed
        self.cases: Dict[int, array] = {}
        self.idx_to_status: Dict[int, int] = {}
        self.path_codes: List[array] = [array("I") for _ in self.pairs]
        self.path_values: List[List[Optional[Tuple[str, ...]]]] = [
            [None] for _ in self.pairs
        ]
        self._build(progress_callback, progress_every)

    @property
    def pair_count(self) -> int:
        return len(self.pairs)

    @property
    def status_masks(self) -> Dict[int, array]:
        return self.cases

    def status_tuple(self, mask: int) -> Status:
        return tuple(bool(mask & (1 << i)) for i in range(self.pair_count))

    def path(self, pair_index: int, frame_index: int) -> Optional[Tuple[str, ...]]:
        code = self.path_codes[pair_index][frame_index]
        return self.path_values[pair_index][code] if code else None

    def _build(self, progress_callback, progress_every: int) -> None:
        rnd = random.Random(self.seed)
        path_maps: List[Dict[Tuple[str, ...], int]] = [dict() for _ in self.pairs]
        for frame_index in range(self.trials):
            graph = nx.Graph()
            graph.add_nodes_from(self.nodes)
            for u, v in self.edges:
                if rnd.random() < self.p_edge:
                    graph.add_edge(u, v)

            mask = 0
            for pi, (source, destination) in enumerate(self.pairs):
                try:
                    path = tuple(map(str, nx.shortest_path(graph, source, destination)))
                except (nx.NetworkXNoPath, nx.NodeNotFound):
                    path = None
                if path is not None:
                    mask |= 1 << pi
                    code = path_maps[pi].get(path)
                    if code is None:
                        code = len(self.path_values[pi])
                        path_maps[pi][path] = code
                        self.path_values[pi].append(path)
                else:
                    code = 0
                self.path_codes[pi].append(code)
            self.idx_to_status[frame_index] = mask
            self.cases.setdefault(mask, array("I")).append(frame_index)
            if progress_callback and ((frame_index + 1) % max(1, progress_every) == 0 or frame_index + 1 == self.trials):
                progress_callback(frame_index + 1, self.trials)

    def select(self, timeline: Sequence[Sequence[Optional[int]]], seed: Optional[int] = None,
               no_double: bool = True) -> List[int]:
        """Select exact-status frames while enforcing repeated path IDs."""
        rnd = random.Random(seed)
        available = {mask: list(indices) for mask, indices in self.cases.items()}
        bound: List[Dict[int, int]] = [dict() for _ in self.pairs]
        selected: List[int] = []
        used = set()
        for entry in timeline:
            mask = sum((1 << i) for i, value in enumerate(entry) if value is not None)
            candidates = available.get(mask, [])
            candidates = [i for i in candidates if not no_double or i not in used]
            for pi, pid in enumerate(entry):
                if pid is None:
                    continue
                if pi in bound and pid in bound[pi]:
                    candidates = [i for i in candidates if self.path_codes[pi][i] == bound[pi][pid]]
            if not candidates:
                raise RuntimeError(f"No exact compact MPC candidate for status mask {mask}")
            chosen = rnd.choice(candidates)
            for pi, pid in enumerate(entry):
                if pid is not None and pid not in bound[pi]:
                    bound[pi][pid] = self.path_codes[pi][chosen]
            selected.append(chosen)
            used.add(chosen)
            if no_double:
                available[mask].remove(chosen)
        return selected

    def regenerate(self, indices: Iterable[int]) -> Dict[int, nx.Graph]:
        """Replay the seeded sampler and retain only requested graph indices."""
        wanted = set(indices)
        rnd = random.Random(self.seed)
        result: Dict[int, nx.Graph] = {}
        for frame_index in range(self.trials):
            graph = nx.Graph()
            graph.add_nodes_from(self.nodes)
            for u, v in self.edges:
                if rnd.random() < self.p_edge:
                    graph.add_edge(u, v)
            if frame_index in wanted:
                result[frame_index] = graph.copy()
            if frame_index >= max(wanted, default=-1) and len(result) == len(wanted):
                break
        if len(result) != len(wanted):
            raise RuntimeError("Selected frame index is outside the compact pool")
        return result

    def memory_summary(self) -> dict:
        return {
            "trials": self.trials,
            "pairs": len(self.pairs),
            "unique_status_masks": len(self.cases),
            "path_code_bytes": sum(len(values) * values.itemsize for values in self.path_codes),
            "status_index_bytes": sum(len(values) * values.itemsize for values in self.cases.values()),
            "full_graphs_retained": 0,
        }
