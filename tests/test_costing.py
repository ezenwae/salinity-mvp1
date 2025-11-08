from app.core.receipt import compute_cost

def test_compute_cost():
    assert abs(compute_cost(4.30, 2700, 1) - 3.225) < 1e-6
