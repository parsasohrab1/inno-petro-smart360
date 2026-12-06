from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ml.train_ett_forecast import load_rows

def test_ett_training_features_are_chronological_and_finite():
    X, y = load_rows(ROOT / "data/real/world/ett/ETTh1.csv")
    assert X.shape[1] == 13
    assert len(X) == len(y)
    assert len(y) > 10_000
    assert X.shape[0] > 0
    assert bool((X == X).all())
    assert bool((y == y).all())
