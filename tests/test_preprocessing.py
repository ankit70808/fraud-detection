import pandas as pd

from src.data.preprocessing import load_raw_data
from src.data.preprocessing import load_clean_data


def make_small_file(tmp_path):
    # 4 rows, the 3rd row is exactly the same as the 1st row
    data = pd.DataFrame({
        "Time": [0.0, 1.0, 0.0, 2.0],
        "V1": [0.5, 0.1, 0.5, 0.3],
        "Amount": [10.0, 20.0, 10.0, 30.0],
        "Class": [0, 1, 0, 0]
    })
    path = tmp_path / "small.csv"
    data.to_csv(path, index=False)
    return path


def test_duplicate_flag(tmp_path):
    path = make_small_file(tmp_path)
    df = load_raw_data(path)

    assert len(df) == 4
    assert list(df["row_number"]) == [1, 2, 3, 4]
    assert list(df["is_duplicate"]) == [0, 0, 1, 0]


def test_clean_data_removes_repeated_row(tmp_path):
    path = make_small_file(tmp_path)
    df = load_clean_data(path)

    # the first copy is kept, the repeated row 3 is removed
    assert len(df) == 3
    assert list(df["row_number"]) == [1, 2, 4]
    assert "is_duplicate" not in df.columns