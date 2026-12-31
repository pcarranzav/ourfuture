"""Module 4: Game Theory, Social Contracts & Geopolitics."""

from ourfuture.module4.domestic_bargaining import (
    DomesticBargainingParams,
    default_domestic_params,
    solve_domestic_bargaining_spe,
    sweep_domestic_phase_diagram,
)
from ourfuture.module4.geopolitics import (
    BlocProfile,
    default_global_blocs,
    solve_geopolitical_regimes,
    solve_superpower_diffusion_game,
)
from ourfuture.module4.state_capture import (
    solve_lab_state_game,
    sweep_race_pressure_curve,
)

__all__ = [
    "DomesticBargainingParams",
    "default_domestic_params",
    "solve_domestic_bargaining_spe",
    "sweep_domestic_phase_diagram",
    "solve_lab_state_game",
    "sweep_race_pressure_curve",
    "BlocProfile",
    "default_global_blocs",
    "solve_geopolitical_regimes",
    "solve_superpower_diffusion_game",
]
