"""Problem instances aligned with Wang et al. (2025) and its supplementary Table A1.

Arrival rates come from Data/table_A1_arrival_rates.csv (hourly averages of the hospital's EMD, 2016-2017;
Sunday 21-22 = 16.74 as in the source). Wang et al. call half of these rates the "medium load" (their base
problem) and the actual rates the "high load".

Instances for this study (nurses and physicians):
  medium : 0.5 x weekday rates, 6 consultation rooms, part-time shifts at 8, 9, 10, 14, 15, 19
           (Wang et al.'s base problem, per weekday)
  large  : 1.0 x weekday rates, 10 consultation rooms, part-time shifts at 8, 9, 10, 13, 14, 15, 17, 18, 19
           (Wang et al.'s real case: actual rates, 10 rooms, 9 candidate part-time shifts; which nine shifts
           they used is not reported, this set is an assumption). Every shift ends by 22:00, the end of the
           hospital's part-time window (Wang et al., Section 4.1: part-time shifts from 7:00 a.m. to 10:00 p.m.).
           Until 2026-12-11 the set ended with 20 (20:00-23:00), which breaks that window; those results are
           archived in results/_archive_pt20/ (see revision.py).
Physician-only benchmark instances (one representative day = the "Average" column):
  wang_base     : 0.5 x average, 6 rooms, 6 part-time shifts  -> published optimum 86.656 (Slack-k)
  wang_high     : 1.0 x average, 6 rooms, 6 part-time shifts  -> published optimum 160.502 (Slack-k)
  wang_problem2 : 1.0 x average, 10 rooms, 6 part-time shifts -> ESB&B-AP 143.458 (Table 3 of the paper)
"""
import os
from dataclasses import dataclass, field

import pandas as pd

from ed_model import ModelConfig

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "Data")
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
PT6 = [8, 9, 10, 14, 15, 19]
PT9 = [8, 9, 10, 13, 14, 15, 17, 18, 19]
PT9_UNTIL_2026_12_11 = [8, 9, 10, 13, 14, 15, 18, 19, 20]   # superseded: 20:00-23:00 breaks the 07-22 window
PT_WINDOW = (7, 22)   # part-time shifts must lie within 07:00-22:00 (Wang et al., 2025, Section 4.1)

# Calibrated, validated settings (see DATA_CHECK.md, Section 10)
ALIGNED = dict(policy="slack", slack_k=(15.0, 15.0), consult_cap=3.5, consult_mean_is_scale=True)
WAIT_INCLUDES_REVISIT = True
DELAY_ON = "first"


@dataclass
class AlignedInstance:
    name: str
    rates: list                 # rates[d][h]: arrivals per hour on day d (0 = Monday) at clock hour h
    rooms: int
    pt_starts: list
    test_units: int = 1
    description: str = ""
    weekly: bool = True          # False: one representative day (Average column) used for every day
    extra: dict = field(default_factory=dict)

    @property
    def num_parttime_shifts(self):
        return len(self.pt_starts)

    def config(self, nurses):
        return ModelConfig(nurses=nurses, test_units=self.test_units, **ALIGNED, **self.extra)

    def day_rates(self, day):
        return self.rates[day % len(self.rates)]


def table_a1():
    return pd.read_csv(os.path.join(DATA, "table_A1_arrival_rates.csv"))


VARIANT_SEP = "__"


def base_name(name):
    """'large__ft__L1.25' -> 'large'."""
    return name.split(VARIANT_SEP)[0]


def get_instance(name):
    """Base instance, or a variant written as <base>__<mod>__<mod>... with the modifiers
      ft        no part-time shifts (full-time staffing only)
      L<x>      arrival rates multiplied by x (relative to the base instance), e.g. L1.25
      R<n>      n consulting rooms
      pt6, pt9  the part-time start times of the medium (6) or large (9) instance
      tri<x>    mean triage time of x minutes (nurse extension), e.g. tri3
      ns<x>     the nurse is needed for the share x of each consultation (nurse extension), e.g. ns0.5
    e.g. 'large__ft' (the large instance without part-time shifts) or 'large__L0.5' (half the rates of the large
    instance, still with 10 rooms and 9 part-time shifts)."""
    base, *mods = name.split(VARIANT_SEP)
    inst = _base_instance(base)
    for mod in mods:
        if mod == "ft":
            inst.pt_starts = []
        elif mod.startswith("L"):
            f = float(mod[1:])
            inst.rates = [[f * r for r in day] for day in inst.rates]
        elif mod.startswith("R"):
            inst.rooms = int(mod[1:])
        elif mod in ("pt6", "pt9"):
            inst.pt_starts = list(PT6 if mod == "pt6" else PT9)
        elif mod.startswith("ns"):
            inst.extra["nurse_share"] = float(mod[2:])
        elif mod.startswith("tri"):
            inst.extra["triage_mean"] = float(mod[3:])
        else:
            raise KeyError(f"unknown modifier {mod!r} in instance name {name!r}")
    if mods:
        inst.name = name
        inst.description += " | variant: " + ", ".join(mods)
    return inst


def _base_instance(name):
    df = table_a1()
    week = [df[d].tolist() for d in DAYS]
    avg = [df["Average"].tolist()]
    scale = lambda rates, f: [[f * r for r in day] for day in rates]  # noqa: E731
    specs = {
        "medium": (scale(week, 0.5), 6, PT6, True, "0.5 x weekday rates, 6 rooms, 6 part-time shifts"),
        "large": (scale(week, 1.0), 10, PT9, True, "1.0 x weekday rates, 10 rooms, 9 part-time shifts"),
        "wang_base": (scale(avg, 0.5), 6, PT6, False, "Wang et al. base problem (0.5 x average, 6 rooms)"),
        "wang_high": (scale(avg, 1.0), 6, PT6, False, "Wang et al. high load (1.0 x average, 6 rooms)"),
        "wang_problem2": (scale(avg, 1.0), 10, PT6, False, "Wang et al. Problem 2 (1.0 x average, 10 rooms)"),
    }
    if name not in specs:
        raise KeyError(f"unknown instance {name}; choose from {sorted(specs)}")
    rates, rooms, pts, weekly, desc = specs[name]
    return AlignedInstance(name=name, rates=rates, rooms=rooms, pt_starts=list(pts), description=desc,
                           weekly=weekly, extra={})


INSTANCE_NAMES = ["medium", "large", "wang_base", "wang_high", "wang_problem2"]
