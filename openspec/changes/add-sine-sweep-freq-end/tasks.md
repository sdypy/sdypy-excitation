## 1. Implementation

- [ ] 1.1 Add the parameter `freq_end` to `sine_sweep` in `sdypy/excitation/signals.py`
- [ ] 1.2 Docstring: the time at which `phi_end` and `freq_end` apply, and an example of a sweep generated in blocks in a loop

## 2. Tests (`tests/test_excitation.py`, verifiers of the requirements)

- [ ] 2.1 *The end frequency applies one time step after the last sample*: `test_freq_end_is_one_step_after_freq_stop`
- [ ] 2.2 *A sweep can be continued in blocks*: `test_freq_end_continues_sweep_in_loop`
- [ ] 2.3 *The end frequency does not change the other returned values*: `test_freq_end_return_values`

## 3. Checks

- [ ] 3.1 `pytest` passes and the documentation builds
- [ ] 3.2 The hub's sibling checkers run against this package: `check_public_api.py` and `check_sibling_template.py` pass, and `check_nomenclature.py` reports nothing about `freq_end`
