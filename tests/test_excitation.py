# -*- coding: utf-8 -*-
"""
Functional tests for sdypy.excitation (implemented in sdypy.excitation.signals).

All eleven curated functions are covered:
  burst_random, get_kurtosis, get_psd, impulse, nonstationary_signal,
  normal_random, pseudo_random, random_gaussian, sine_sweep,
  stationary_nongaussian_signal, uniform_random.

Import path: ``from sdypy import excitation``
"""

import numpy as np
import pytest

from sdypy import excitation


# ---------------------------------------------------------------------------
# Shared helpers / fixtures
# ---------------------------------------------------------------------------

SEED = 42
N = 4096  # large enough for statistical tests
FS = 1000.0  # Hz

# Build a standard frequency vector and flat PSD used by several tests
M = N // 2 + 1
FREQ = np.arange(0, M) * FS / N  # [0, FS/2] inclusive
FREQ_LO = 100.0   # Hz
FREQ_HI = 200.0   # Hz
VARIANCE = 2.0

PSD_FLAT = excitation.get_psd(FREQ, FREQ_LO, FREQ_HI, variance=VARIANCE)


def _rg(seed=SEED):
    return np.random.default_rng(seed)


# ===========================================================================
# uniform_random
# ===========================================================================

class TestUniformRandom:
    """uniform_random(N, rg=None) -> array[N]"""

    def test_shape(self):
        x = excitation.uniform_random(N, rg=_rg())
        assert x.shape == (N,)

    def test_dtype_float(self):
        x = excitation.uniform_random(N, rg=_rg())
        assert np.issubdtype(x.dtype, np.floating)

    def test_all_finite(self):
        x = excitation.uniform_random(N, rg=_rg())
        assert np.all(np.isfinite(x))

    def test_bounds(self):
        """Output is normalized by max(abs), so values must be in [-1, 1]
        and the maximum absolute value must equal 1."""
        x = excitation.uniform_random(N, rg=_rg())
        assert np.all(x >= -1.0)
        assert np.all(x <= 1.0)
        assert pytest.approx(np.max(np.abs(x)), abs=1e-12) == 1.0

    def test_reproducible(self):
        x1 = excitation.uniform_random(N, rg=_rg())
        x2 = excitation.uniform_random(N, rg=_rg())
        np.testing.assert_array_equal(x1, x2)


# ===========================================================================
# normal_random
# ===========================================================================

class TestNormalRandom:
    """normal_random(N, rg=None) -> array[N]"""

    def test_shape(self):
        x = excitation.normal_random(N, rg=_rg())
        assert x.shape == (N,)

    def test_dtype_float(self):
        x = excitation.normal_random(N, rg=_rg())
        assert np.issubdtype(x.dtype, np.floating)

    def test_all_finite(self):
        x = excitation.normal_random(N, rg=_rg())
        assert np.all(np.isfinite(x))

    def test_normalized_max(self):
        """Normalized by max(abs) — peak absolute value must equal exactly 1."""
        x = excitation.normal_random(N, rg=_rg())
        assert pytest.approx(np.max(np.abs(x)), abs=1e-12) == 1.0

    def test_mean_near_zero(self):
        """For large N the sample mean of a standard-normal draw divided by
        max(abs) is still very close to 0.  Tolerance is generous (0.05)."""
        x = excitation.normal_random(N, rg=_rg())
        assert abs(np.mean(x)) < 0.05

    def test_reproducible(self):
        x1 = excitation.normal_random(N, rg=_rg())
        x2 = excitation.normal_random(N, rg=_rg())
        np.testing.assert_array_equal(x1, x2)


# ===========================================================================
# pseudo_random
# ===========================================================================

class TestPseudoRandom:
    """pseudo_random(N, rg=None) -> array[N]

    Unit amplitude spectrum + random phase => each frequency bin has the same
    magnitude in the amplitude spectrum.  After IRFFT and normalization the
    output has shape (N,) with peak absolute value == 1.
    """

    def test_shape(self):
        x = excitation.pseudo_random(N, rg=_rg())
        assert x.shape == (N,)

    def test_all_finite(self):
        x = excitation.pseudo_random(N, rg=_rg())
        assert np.all(np.isfinite(x))

    def test_normalized_max(self):
        x = excitation.pseudo_random(N, rg=_rg())
        assert pytest.approx(np.max(np.abs(x)), abs=1e-12) == 1.0

    def test_flat_amplitude_spectrum(self):
        """The RFFT magnitudes of a *single* pseudo-random signal should all
        be equal (flat spectrum) after undoing the normalization."""
        x = excitation.pseudo_random(N, rg=_rg())
        # Undo normalization: multiply back by max(abs) before IRFFT;
        # here we just check that the raw output's amplitude spectrum is flat.
        # Because the signal is normalized *after* IRFFT the magnitudes of the
        # RFFT are proportional to the original unit amplitudes, so all bins
        # must have the same magnitude.
        spectrum = np.abs(np.fft.rfft(x))
        # Exclude DC and Nyquist bins which may differ due to real-signal FFT
        mags = spectrum[1:-1]
        rel_std = np.std(mags) / np.mean(mags)
        # For a perfect pseudo-random signal rel_std should be ~0; allow small
        # numerical noise
        assert rel_std < 0.01, f"Amplitude spectrum not flat: rel_std={rel_std:.4f}"

    def test_reproducible(self):
        x1 = excitation.pseudo_random(N, rg=_rg())
        x2 = excitation.pseudo_random(N, rg=_rg())
        np.testing.assert_array_equal(x1, x2)


# ===========================================================================
# burst_random
# ===========================================================================

class TestBurstRandom:
    """burst_random(N, A, ratio, distribution, n_bursts, periodic_bursts, rg)"""

    def test_shape_single_burst(self):
        x = excitation.burst_random(N, rg=_rg())
        assert x.shape == (N,)

    def test_shape_multiple_bursts(self):
        n_bursts = 3
        x = excitation.burst_random(N, n_bursts=n_bursts, rg=_rg())
        assert x.shape == (N * n_bursts,)

    def test_all_finite(self):
        x = excitation.burst_random(N, rg=_rg())
        assert np.all(np.isfinite(x))

    def test_trailing_zeros_ratio(self):
        """With ratio=0.3, the last 70 % of each N-block must be zero."""
        ratio = 0.3
        x = excitation.burst_random(N, ratio=ratio, rg=_rg())
        n_zero = int(np.floor(N * (1 - ratio)))
        assert np.all(x[-n_zero:] == 0.0)

    @pytest.mark.parametrize("periodic", [True, False])
    def test_subsample_zero_region_equals_full_burst(self, periodic):
        kwargs = dict(N=64, n_bursts=2, periodic_bursts=periodic)
        near_full = excitation.burst_random(ratio=0.99, rg=_rg(), **kwargs)
        full = excitation.burst_random(ratio=1.0, rg=_rg(), **kwargs)
        np.testing.assert_array_equal(near_full, full)

    @pytest.mark.parametrize("ratio", [-0.5, 0, 1.01, 2, float("nan")])
    def test_ratio_out_of_range_raises(self, ratio):
        with pytest.raises(ValueError, match="ratio"):
            excitation.burst_random(N, ratio=ratio, rg=_rg())

    def test_nonzero_burst_region(self):
        """The burst region (first ratio*N samples) must have at least one
        non-zero sample."""
        ratio = 0.5
        x = excitation.burst_random(N, ratio=ratio, rg=_rg())
        n_burst = int(np.floor(N * ratio))
        assert np.any(x[:n_burst] != 0.0)

    def test_amplitude_uniform(self):
        """For uniform distribution, amplitude A scales the peak (before
        normalization the uniform draw is already normalized, then * A)."""
        A = 5.0
        x = excitation.burst_random(N, A=A, ratio=1.0, distribution='uniform', rg=_rg())
        assert np.max(np.abs(x)) == pytest.approx(A, rel=1e-6)

    def test_dtype_float(self):
        x = excitation.burst_random(N, rg=_rg())
        assert np.issubdtype(x.dtype, np.floating)

    def test_reproducible(self):
        x1 = excitation.burst_random(N, n_bursts=2, rg=_rg())
        x2 = excitation.burst_random(N, n_bursts=2, rg=_rg())
        np.testing.assert_array_equal(x1, x2)


# ===========================================================================
# sine_sweep
# ===========================================================================

class TestSineSweep:
    """sine_sweep(time, phi, freq_start, sweep_rate/freq_stop, mode, ...)"""

    # Build a time vector: 10 s at 1000 Sa/s
    T = 10.0
    fs_sweep = 1000.0
    N_sweep = int(T * fs_sweep)
    t = np.arange(N_sweep) / fs_sweep
    F_START = 5.0    # Hz
    F_STOP = 50.0    # Hz

    def test_shape(self):
        x = excitation.sine_sweep(self.t, freq_start=self.F_START,
                                   freq_stop=self.F_STOP)
        assert x.shape == (self.N_sweep,)

    def test_all_finite(self):
        x = excitation.sine_sweep(self.t, freq_start=self.F_START,
                                   freq_stop=self.F_STOP)
        assert np.all(np.isfinite(x))

    def test_amplitude_unity(self):
        """A pure sine sweep should have values in [-1, 1]."""
        x = excitation.sine_sweep(self.t, freq_start=self.F_START,
                                   freq_stop=self.F_STOP)
        assert np.max(np.abs(x)) <= 1.0 + 1e-9

    def test_instantaneous_frequency_start(self):
        """Use freq_return=True to get the instantaneous frequency array.
        The first sample should match freq_start."""
        _, _, freq = excitation.sine_sweep(
            self.t, freq_start=self.F_START, freq_stop=self.F_STOP,
            freq_return=True
        )
        assert freq[0] == pytest.approx(self.F_START, abs=0.5)

    def test_instantaneous_frequency_end(self):
        """The last sample of the freq array should match freq_stop."""
        _, _, freq = excitation.sine_sweep(
            self.t, freq_start=self.F_START, freq_stop=self.F_STOP,
            freq_return=True
        )
        assert freq[-1] == pytest.approx(self.F_STOP, abs=0.5)

    def test_freq_return_shape(self):
        s, phi_end, freq = excitation.sine_sweep(
            self.t, freq_start=self.F_START, freq_stop=self.F_STOP,
            freq_return=True
        )
        assert s.shape == (self.N_sweep,)
        assert freq.shape == (self.N_sweep,)

    @pytest.mark.parametrize("mode,rate", [("linear", 3.0), ("logarithmic", 24.0)])
    @pytest.mark.parametrize("phi", [-0.37, 0.43])
    @pytest.mark.parametrize("freq_return", [False, True])
    def test_end_phase_continues_sweep(self, mode, rate, phi, freq_return):
        t = np.arange(50) * 0.02
        f0 = 4.0
        args = dict(mode=mode, sweep_rate=rate)
        start, end_phase, *_ = excitation.sine_sweep(
            t[:25], phi=phi, freq_start=f0, phi_end=not freq_return,
            freq_return=freq_return, **args
        )
        f_next = f0 + rate*t[25] if mode == "linear" else f0 * 2**(rate*t[25] / 60)
        rest = excitation.sine_sweep(t[:25], phi=end_phase, freq_start=f_next, **args)
        full = excitation.sine_sweep(t, phi=phi, freq_start=f0, **args)
        np.testing.assert_allclose(np.concatenate([start, rest]), full, atol=1e-12)

    @pytest.mark.parametrize("mode,rate", [
        ("linear", 3.0), ("linear", -1.5), ("logarithmic", 24.0), ("logarithmic", -24.0)])
    def test_freq_end_continues_sweep_in_loop(self, mode, rate):
        """Blocks joined with `phi_end` and `freq_end` equal one sweep; the
        last sample of a block is not repeated."""
        n, n_blocks, dt = 25, 4, 0.02
        args = dict(sweep_rate=rate, mode=mode)
        phi, freq = 0.43, 8.0
        blocks = []
        for _ in range(n_blocks):
            x, phi, freq = excitation.sine_sweep(
                np.arange(n) * dt, phi=phi, freq_start=freq, freq_end=True, **args)
            blocks.append(x)
        full, phi_full, freq_full = excitation.sine_sweep(
            np.arange(n * n_blocks) * dt, phi=0.43, freq_start=8.0, freq_end=True, **args)
        np.testing.assert_allclose(np.concatenate(blocks), full, atol=1e-11)
        np.testing.assert_allclose([phi, freq], [phi_full, freq_full], rtol=1e-12)

    @pytest.mark.parametrize("mode", ["linear", "logarithmic"])
    def test_freq_end_is_one_step_after_freq_stop(self, mode):
        t = np.arange(51) * 0.02  # 0 to 1 s
        *_, freq_end = excitation.sine_sweep(
            t, freq_start=4.0, freq_stop=8.0, mode=mode, freq_end=True)
        expected = 8.0 + 4.0 * 0.02 if mode == "linear" else 8.0 * 2**0.02
        assert freq_end == pytest.approx(expected, rel=1e-12)

    @pytest.mark.parametrize("mode", ["linear", "logarithmic"])
    @pytest.mark.parametrize("phi_end", [False, True])
    def test_freq_end_return_values(self, mode, phi_end):
        """`freq_end` adds to the returned values and changes none of them."""
        args = dict(phi=0.43, freq_start=4.0, freq_stop=8.0, mode=mode, phi_end=phi_end)
        t = np.arange(50) * 0.02
        x, phase, freq = excitation.sine_sweep(t, freq_return=True, **args)
        short = excitation.sine_sweep(t, freq_end=True, **args)
        full = excitation.sine_sweep(t, freq_return=True, freq_end=True, **args)
        assert len(short) == 3 and len(full) == 4
        assert np.ndim(short[2]) == 0
        assert short[2] == full[3]
        for out in (short, full):
            np.testing.assert_array_equal(out[0], x)
            assert out[1] == phase
        np.testing.assert_array_equal(full[2], freq)

    def test_freq_monotonically_increasing_linear(self):
        """For a linear up-sweep the instantaneous frequency should be
        strictly increasing."""
        _, _, freq = excitation.sine_sweep(
            self.t, freq_start=self.F_START, freq_stop=self.F_STOP,
            freq_return=True
        )
        assert np.all(np.diff(freq) >= 0)

    def test_logarithmic_mode(self):
        """Logarithmic sweep should produce a valid array of same shape."""
        x = excitation.sine_sweep(
            self.t, freq_start=self.F_START, freq_stop=self.F_STOP,
            mode='logarithmic'
        )
        assert x.shape == (self.N_sweep,)
        assert np.all(np.isfinite(x))


# ===========================================================================
# impulse
# ===========================================================================

class TestImpulse:
    """impulse(N, n_start, width, amplitude, window)"""

    def test_shape(self):
        x = excitation.impulse(N)
        assert x.shape == (N,)

    def test_all_finite(self):
        x = excitation.impulse(N)
        assert np.all(np.isfinite(x))

    def test_peak_amplitude(self):
        """The maximum value of an impulse should equal the specified amplitude."""
        amp = 3.5
        x = excitation.impulse(N, amplitude=amp)
        assert pytest.approx(np.max(x), rel=1e-6) == amp

    def test_zeros_before_n_start(self):
        """All samples before n_start must be zero."""
        n_start = 100
        x = excitation.impulse(N, n_start=n_start, width=50)
        assert np.all(x[:n_start] == 0.0)

    def test_zeros_after_pulse_end(self):
        """All samples after n_start+width must be zero."""
        n_start = 100
        width = 50
        x = excitation.impulse(N, n_start=n_start, width=width)
        assert np.all(x[n_start + width:] == 0.0)

    def test_peak_location(self):
        """The peak should fall somewhere between n_start and n_start+width."""
        n_start = 200
        width = 100
        x = excitation.impulse(N, n_start=n_start, width=width)
        peak_idx = np.argmax(x)
        assert n_start <= peak_idx < n_start + width

    def test_triangular_window(self):
        x = excitation.impulse(N, n_start=0, width=100, window='triang')
        assert x.shape == (N,)
        assert np.all(np.isfinite(x))


# ===========================================================================
# get_psd
# ===========================================================================

class TestGetPsd:
    """get_psd(freq, freq_lower, freq_upper, variance=1)"""

    def test_shape(self):
        assert PSD_FLAT.shape == (M,)

    def test_all_finite(self):
        assert np.all(np.isfinite(PSD_FLAT))

    def test_zeros_outside_band(self):
        """PSD must be zero outside [freq_lower, freq_upper]."""
        outside = (FREQ < FREQ_LO) | (FREQ > FREQ_HI)
        assert np.all(PSD_FLAT[outside] == 0.0)

    def test_flat_inside_band(self):
        """PSD must be constant (flat) inside the band."""
        inside = (FREQ >= FREQ_LO) & (FREQ <= FREQ_HI)
        values = PSD_FLAT[inside]
        assert np.std(values) == pytest.approx(0.0, abs=1e-14)

    def test_variance_integral(self):
        """The integral (sum * df) of a one-sided PSD must equal the variance.

        Each frequency in the band represents a bin of width df, so the band
        is n * df wide, not freq[inside][-1] - freq[inside][0].
        """
        df = FREQ[1] - FREQ[0]
        assert np.sum(PSD_FLAT) * df == pytest.approx(VARIANCE, rel=1e-9)

    @pytest.mark.parametrize('freq_upper', [100.1, 100.5, 101., 110., 200.])
    def test_signal_variance(self, freq_upper):
        """The generated signal has the requested variance, also for a narrow band."""
        n, fs = 10000, 1000
        freq = np.arange(n // 2 + 1) * fs / n
        psd = excitation.get_psd(freq, 100., freq_upper, variance=VARIANCE)
        x = excitation.random_gaussian(n, psd, fs, rg=_rg())
        assert np.var(x) == pytest.approx(VARIANCE, rel=1e-9)

    @pytest.mark.parametrize('freq', [
        np.arange(10.)[::-1],                 # decreasing
        np.array([0., 1., 2., 2., 3., 4.]),   # repeated value
        np.array([0., 1., 3., 2., 4., 5.]),   # not sorted
        np.array([0., 1., 2., np.nan, 4.]),
    ])
    def test_freq_not_increasing(self, freq):
        with pytest.raises(ValueError, match='strictly increasing'):
            excitation.get_psd(freq, 1., 4.)

    @pytest.mark.parametrize('lower, upper', [(1.1, 1.9), (0.9, 1.1), (2., 2.)])
    def test_band_without_positive_width(self, lower, upper):
        freq = np.arange(4.0)
        with pytest.raises(ValueError, match='frequency band'):
            excitation.get_psd(freq, lower, upper)

    def test_amplitude_known_flat(self):
        """For variance=1 and a 10 Hz band (100-110 Hz) the PSD value should
        equal 1/11 (units: unit^2/Hz): 11 frequencies, each 1 Hz wide."""
        freq = np.arange(0, 501, 1.0)  # 0..500 Hz, df=1 Hz
        psd = excitation.get_psd(freq, 100.0, 110.0, variance=1.0)
        inside = (freq >= 100.0) & (freq <= 110.0)
        expected = 1.0 / 11.0
        np.testing.assert_allclose(psd[inside], expected, rtol=1e-9)


# ===========================================================================
# random_gaussian
# ===========================================================================

class TestRandomGaussian:
    """random_gaussian(N, PSD, fs, rg=None) -> array[N]"""

    def test_shape(self):
        x = excitation.random_gaussian(N, PSD_FLAT, FS, rg=_rg())
        assert x.shape == (N,)

    def test_all_finite(self):
        x = excitation.random_gaussian(N, PSD_FLAT, FS, rg=_rg())
        assert np.all(np.isfinite(x))

    def test_dtype_float(self):
        x = excitation.random_gaussian(N, PSD_FLAT, FS, rg=_rg())
        assert np.issubdtype(x.dtype, np.floating)

    def test_mean_near_zero(self):
        """IFFT of random phase with zero DC → mean ≈ 0."""
        x = excitation.random_gaussian(N, PSD_FLAT, FS, rg=_rg())
        assert abs(np.mean(x)) < 0.5  # generous: the PSD has zero DC energy

    def test_reproducible(self):
        x1 = excitation.random_gaussian(N, PSD_FLAT, FS, rg=_rg())
        x2 = excitation.random_gaussian(N, PSD_FLAT, FS, rg=_rg())
        np.testing.assert_array_equal(x1, x2)

    def test_variance_order_of_magnitude(self):
        """The sample variance should be within a factor of 4 of the nominal
        variance (large-N, fixed seed gives good convergence)."""
        x = excitation.random_gaussian(N, PSD_FLAT, FS, rg=_rg())
        sample_var = np.var(x)
        assert VARIANCE / 4 < sample_var < VARIANCE * 4


# ===========================================================================
# get_kurtosis
# ===========================================================================

class TestGetKurtosis:
    """get_kurtosis(signal) -> float"""

    def test_gaussian_kurtosis_near_3(self):
        """For a large Gaussian sample the kurtosis should be close to 3."""
        rg = _rg()
        gauss = rg.standard_normal(100_000)
        k = excitation.get_kurtosis(gauss)
        assert abs(k - 3.0) < 0.1, f"kurtosis={k:.4f}, expected ~3"

    def test_nongaussian_kurtosis_greater_3(self):
        """A signal generated with stationary_nongaussian_signal(k_u=5) should
        have kurtosis clearly above 3."""
        x_ng = excitation.stationary_nongaussian_signal(
            N, PSD_FLAT, FS, k_u=5, rg=_rg()
        )
        k = excitation.get_kurtosis(x_ng)
        assert k > 3.5, f"kurtosis={k:.4f}, expected > 3.5 for k_u=5 target"

    def test_scalar_output(self):
        rg = _rg()
        x = rg.standard_normal(1000)
        k = excitation.get_kurtosis(x)
        assert np.ndim(k) == 0  # scalar

    def test_deterministic(self):
        """Same input → same kurtosis."""
        rg = _rg()
        x = rg.standard_normal(5000)
        assert excitation.get_kurtosis(x) == excitation.get_kurtosis(x)


# ===========================================================================
# stationary_nongaussian_signal
# ===========================================================================

class TestStationaryNongaussian:
    """stationary_nongaussian_signal(N, PSD, fs, s_k, k_u, mean, rg)"""

    def test_shape(self):
        x = excitation.stationary_nongaussian_signal(N, PSD_FLAT, FS, rg=_rg())
        assert x.shape == (N,)

    def test_all_finite(self):
        x = excitation.stationary_nongaussian_signal(N, PSD_FLAT, FS, rg=_rg())
        assert np.all(np.isfinite(x))

    def test_dtype_float(self):
        x = excitation.stationary_nongaussian_signal(N, PSD_FLAT, FS, rg=_rg())
        assert np.issubdtype(x.dtype, np.floating)

    def test_gaussian_default_kurtosis(self):
        """With default k_u=3 (Gaussian) the kurtosis should still be close to 3."""
        x = excitation.stationary_nongaussian_signal(N, PSD_FLAT, FS, k_u=3, rg=_rg())
        k = excitation.get_kurtosis(x)
        assert abs(k - 3.0) < 1.5

    def test_higher_kurtosis_target(self):
        """Requesting k_u=5 should yield kurtosis clearly above Gaussian (>3.5)."""
        x = excitation.stationary_nongaussian_signal(N, PSD_FLAT, FS, k_u=5, rg=_rg())
        k = excitation.get_kurtosis(x)
        assert k > 3.5, f"kurtosis={k:.4f}, expected > 3.5"

    def test_mean_shift(self):
        """Setting mean=2 should shift the sample mean by approximately 2."""
        x = excitation.stationary_nongaussian_signal(
            N, PSD_FLAT, FS, k_u=3, mean=2.0, rg=_rg()
        )
        assert abs(np.mean(x) - 2.0) < 1.0

    def test_reproducible(self):
        x1 = excitation.stationary_nongaussian_signal(N, PSD_FLAT, FS, rg=_rg())
        x2 = excitation.stationary_nongaussian_signal(N, PSD_FLAT, FS, rg=_rg())
        np.testing.assert_array_equal(x1, x2)


# ===========================================================================
# nonstationary_signal
# ===========================================================================

class TestNonstationarySignal:
    """nonstationary_signal(N, PSD, fs, k_u, modulating_signal, ..., seed, SQ)

    Uses `seed` (int) for reproducibility, not `rg`.
    """
    # Build a PSD for the modulating signal in a lower frequency band
    FREQ_LO_MOD = 1.0
    FREQ_HI_MOD = 10.0
    PSD_MOD = excitation.get_psd(FREQ, FREQ_LO_MOD, FREQ_HI_MOD, variance=1.0)

    def test_shape(self):
        x = excitation.nonstationary_signal(
            N, PSD_FLAT, FS,
            modulating_signal=('PSD', self.PSD_MOD),
            seed=SEED
        )
        assert x.shape == (N,)

    def test_all_finite(self):
        x = excitation.nonstationary_signal(
            N, PSD_FLAT, FS,
            modulating_signal=('PSD', self.PSD_MOD),
            seed=SEED
        )
        assert np.all(np.isfinite(x))

    def test_dtype_float(self):
        x = excitation.nonstationary_signal(
            N, PSD_FLAT, FS,
            modulating_signal=('PSD', self.PSD_MOD),
            seed=SEED
        )
        assert np.issubdtype(x.dtype, np.floating)

    def test_unit_variance(self):
        """The output is normalized to unit variance inside the function."""
        x = excitation.nonstationary_signal(
            N, PSD_FLAT, FS,
            modulating_signal=('PSD', self.PSD_MOD),
            seed=SEED
        )
        assert pytest.approx(np.std(x), rel=0.1) == 1.0

    def test_reproducible_with_seed(self):
        """Same integer seed should produce identical outputs."""
        x1 = excitation.nonstationary_signal(
            N, PSD_FLAT, FS,
            modulating_signal=('PSD', self.PSD_MOD),
            seed=SEED
        )
        x2 = excitation.nonstationary_signal(
            N, PSD_FLAT, FS,
            modulating_signal=('PSD', self.PSD_MOD),
            seed=SEED
        )
        np.testing.assert_array_equal(x1, x2)

    def test_higher_kurtosis(self):
        """Requesting k_u=5 should produce kurtosis > 3 (non-Gaussian)."""
        x = excitation.nonstationary_signal(
            N, PSD_FLAT, FS, k_u=5,
            modulating_signal=('PSD', self.PSD_MOD),
            seed=SEED
        )
        k = excitation.get_kurtosis(x)
        assert k > 3.0, f"kurtosis={k:.4f}, expected > 3 for k_u=5 target"
