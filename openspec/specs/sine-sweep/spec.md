# sine-sweep Specification

## Purpose
Continuing a sine sweep with another call of `sine_sweep`, for instance when the sweep is generated in blocks: which phase and frequency the function returns for the next call, and at which time they apply.

## Requirements

### Requirement: The end frequency applies one time step after the last sample
With `freq_end=True`, `sine_sweep` SHALL return as its last value the instantaneous frequency in Hz at `time[-1] + dt`, the time at which `phi_end` applies, where `dt` is the last time step of `time`.

#### Scenario: Sweep defined by its final frequency
- **WHEN** a sweep reaches `freq_stop` at the last sample and is generated with `freq_end=True`
- **THEN** the returned frequency is `freq_stop + sweep_rate * dt` for a linear sweep and `freq_stop * 2**(sweep_rate * dt / 60)` for a logarithmic sweep

### Requirement: A sweep can be continued in blocks
Consecutive calls of `sine_sweep` with the same `sweep_rate` and `mode`, each with `time` starting at 0 and with `phi` and `freq_start` set to the end phase and end frequency of the previous call, SHALL give the same samples as one call over the whole time, within floating-point accuracy.

#### Scenario: Blocks equal one sweep
- **WHEN** a linear or logarithmic sweep, up or down, with a non-zero initial phase is generated in several blocks
- **THEN** the concatenated blocks equal the sweep generated in one call, and the last sample of a block is not repeated as the first sample of the next

### Requirement: The end frequency does not change the other returned values
Setting `freq_end` SHALL NOT change the sweep, the end phase or the frequency array that `sine_sweep` returns.

#### Scenario: End frequency alone
- **WHEN** `sine_sweep` is called with `freq_end=True` and `freq_return=False`, with any value of `phi_end`
- **THEN** it returns the sweep, the end phase and the end frequency, in this order

#### Scenario: End frequency and frequency array
- **WHEN** `sine_sweep` is called with `freq_end=True` and `freq_return=True`
- **THEN** it returns the sweep, the end phase, the frequency array and the end frequency, in this order
