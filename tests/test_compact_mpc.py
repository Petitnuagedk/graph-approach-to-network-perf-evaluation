from pathlib import Path
import sys

import networkx as nx

B0 = Path(__file__).resolve().parents[1] / "simple-graph-experiments-v2" / "beta" / "B0"
sys.path.insert(0, str(B0))
sys.path.insert(0, str(B0 / "pinned_A0R2_5a497f5"))

from compact_mpc import CompactMPCFramePool
from yadygaga.frameGenerator import FrameGenerator


def test_compact_pool_matches_pinned_status_and_paths():
    graph = nx.cycle_graph(8)
    pairs = [(0, 4), (1, 5)]
    legacy = FrameGenerator().generateMPCFrames(graph, pairs, trials=40, p_edge=0.5, seed=7)
    compact = CompactMPCFramePool(graph, pairs, trials=40, p_edge=0.5, seed=7)

    expected_masks = [
        sum(1 << i for i, up in enumerate(status) if up)
        for status in legacy["idx_to_status"].values()
    ]
    assert [compact.idx_to_status[i] for i in range(40)] == expected_masks
    for pair_index in range(len(pairs)):
        for frame_index in range(40):
            assert compact.path(pair_index, frame_index) == legacy["per_pair"][pair_index]["idx_to_path"][frame_index]


def test_compact_pool_does_not_retain_full_graphs():
    pool = CompactMPCFramePool(nx.cycle_graph(8), [(0, 4)], trials=10, p_edge=0.5, seed=7)
    assert pool.memory_summary()["full_graphs_retained"] == 0
    assert len(pool.regenerate([0, 3])) == 2
