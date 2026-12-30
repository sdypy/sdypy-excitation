sdypy-excitation
================

Excitation signal generation for structural dynamics and vibration fatigue.
---------------------------------------------------------------------------

``sdypy-excitation`` is part of the ``sdypy`` framework and holds the excitation signal code
that was developed as the `pyExSi <https://github.com/ladisk/pyExSi>`_ package. It generates:

- random signals: uniform, normal, pseudorandom and burst random,
- sine sweeps: linear and logarithmic, also in consecutive blocks,
- impulses: sine, rectangular, triangular, exponential, sawtooth and other windows,
- random signals defined by a PSD: stationary Gaussian, stationary non-Gaussian and
  non-stationary non-Gaussian.

For more information, see the `showcase notebook <https://github.com/sdypy/sdypy-excitation/blob/master/examples/Showcase.ipynb>`_ and the documentation_.

Installation
------------

.. code:: console

    pip install sdypy-excitation

The package is also installed with the whole framework, ``pip install sdypy``.

Usage
-----

Sine sweep
~~~~~~~~~~

.. code:: python

    import numpy as np
    from sdypy import excitation

    t = np.arange(1000) * 0.01  # time vector [s]
    sweep = excitation.sine_sweep(time=t, freq_start=1, freq_stop=10)

A sweep can also be generated in blocks. With ``freq_end=True``, the phase and the frequency
for the first sample of the next block are returned as well:

.. code:: python

    phi, freq_start = 0, 1
    blocks = []
    for _ in range(5):
        block, phi, freq_start = excitation.sine_sweep(
            time=t, phi=phi, freq_start=freq_start, sweep_rate=0.5, freq_end=True)
        blocks.append(block)
    sweep = np.concatenate(blocks)

Random signals defined by a PSD
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code:: python

    N = 2**16  # number of data points of time signal
    fs = 1024  # sampling frequency [Hz]

    # frequency vector and one-sided flat-shaped PSD from 50 to 100 Hz
    freq = np.arange(N // 2 + 1) * fs / N
    PSD = excitation.get_psd(freq, freq_lower=50, freq_upper=100)

    # stationary Gaussian signal
    gaussian_signal = excitation.random_gaussian(N, PSD, fs)

    # non-stationary non-Gaussian signal with a target kurtosis of 10,
    # by amplitude modulation; the modulating signal is defined by a PSD
    PSD_modulating = excitation.get_psd(freq, freq_lower=1, freq_upper=10)
    nonstationary_signal = excitation.nonstationary_signal(
        N, PSD, fs, k_u=10, modulating_signal=('PSD', PSD_modulating),
        param1_list=np.arange(0.1, 2.1, 0.5),  # p
        param2_list=np.arange(0.1, 2.1, 0.5))  # delta_m

    excitation.get_kurtosis(nonstationary_signal)  # close to the target

Other packages of the ``sdypy`` framework
-----------------------------------------

- `sdypy-EMA <https://github.com/sdypy/sdypy-EMA>`_: Experimental Modal Analysis
- `sdypy-FRF <https://github.com/sdypy/sdypy-FRF>`_: Frequency Response Function estimation
- `sdypy-io <https://github.com/sdypy/sdypy-io>`_: Input/Output operations (LVM files, UFF files)
- `sdypy-model <https://github.com/sdypy/sdypy-model>`_: Modeling of structural dynamics data
- `sdypy-view <https://github.com/sdypy/sdypy-view>`_: Visualization of structural dynamics data


.. _documentation: https://sdypy-excitation.readthedocs.io/en/latest/
