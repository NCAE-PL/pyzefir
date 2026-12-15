from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pyzefir.model.network_elements.capacity_bound import CapacityBound
from pyzefir.parser.elements_parsers.capacity_bound_parser import CapacityBoundParser
from pyzefir.utils.path_manager import DataCategories, DataSubCategories


@pytest.fixture
def capacity_bounds_df(csv_root_path: Path) -> pd.DataFrame:
    return pd.read_csv(
        csv_root_path / f"{DataCategories.SCENARIO}" / "scenario_1" / f"{DataSubCategories.CAPACITY_BOUNDS}.csv"
    )


def test_create_capacity_bounds(capacity_bounds_df: pd.DataFrame) -> None:
    capacity_bounds = CapacityBoundParser(capacity_bounds_df).create()
    target_name = "capa_bounds_gen_stor"

    assert isinstance(capacity_bounds, tuple)
    assert all(isinstance(cb, CapacityBound) for cb in capacity_bounds)
    assert len(capacity_bounds) == capacity_bounds_df.shape[0]

    capacity_bounds_df = capacity_bounds_df.set_index("name")
    assert np.isnan(capacity_bounds_df.loc[target_name, "left_coeff"])
    assert {obj.name: obj for obj in capacity_bounds}[target_name].left_coefficient == pytest.approx(1.0)
