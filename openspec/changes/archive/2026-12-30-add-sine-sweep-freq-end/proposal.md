## Why

`sine_sweep` can return the end phase (`phi_end`) so that a sweep is continued
with another call, for instance when it is generated in blocks. The phase alone
is not enough: the next call also needs `freq_start`, the frequency at the same
time. The caller has to calculate it, with a different formula for each sweep
mode, and the values at hand are the wrong ones: `freq_stop` and the last value
of the returned `freq` both belong to the last sample, while `phi_end` belongs
to the sample after it.

Non-trivial: it adds a public name, the parameter `freq_end`.

## What Changes

- `sine_sweep` gets the optional parameter `freq_end`, `False` by default. When
  it is `True`, the frequency one time step after the last sample is returned
  as the last value, together with the end phase.
- The docstring says at which time `phi_end` and `freq_end` apply and shows a
  sweep generated in blocks in a loop.
- Existing calls return the same values as before.

New name (SEP 2): `freq_end`. The nomenclature table has no entry for it. It
puts the broader term first, like `freq_start` and `freq_stop`, and pairs with
`phi_end`.

## Capabilities

### New Capabilities

- `sine-sweep`: continuing a sine sweep with another call of `sine_sweep`.

### Modified Capabilities

None.

## Impact

- Code: `sine_sweep` in `sdypy/excitation/signals.py`.
- Tests: `tests/test_excitation.py`.
- No new dependencies.
