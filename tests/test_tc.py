import pytest

from scripts.calculate_tc import calculate_tc


@pytest.mark.parametrize("coupling, omega, expected", [
    (0.68, 284.3, 11.57),
    (0.40, 309.9, 1.27),
    (0.33, 715.7, 0.63),
    (0.61, 277.8, 8.17),
])
def test_reproduction(coupling, omega, expected):
    assert calculate_tc(coupling, omega) == pytest.approx(expected, abs=0.015)


@pytest.mark.parametrize("coupling, omega, mu", [
    (0, 277.8, 0.115),
    (0.61, -1, 0.115),
    (0.1, 277.8, 0.115),
    (0.61, 277.8, -0.1),
    (float("nan"), 277.8, 0.115),
])
def test_invalid_parameters(coupling, omega, mu):
    with pytest.raises(ValueError):
        calculate_tc(coupling, omega, mu)
