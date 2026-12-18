..
  Add a single entry in the corresponding section below.
  See https://keepachangelog.com for details

## v2.2.1 (UNRELEASED)

* Add a Reset shortcuts button to the Plot preferences widget and per-axis checkbox controls for selecting arrow-key navigation dimensions in the axes and navigation sliders GUIs. ([#106](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/106))


## v2.2.0 (2026-11-27)
* Add support for Python 3.14 and 3.15; drop support for Python 3.9 and 3.10.
* Add `debounce` decorator to postpone a function's execution until after `wait` seconds
  have elapsed since the last time it was invoked. ([#95](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/95))
* Add widget to interactily find X-ray line in a EDS spectrum. ([#95](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/95))

## v2.1.1 (2026-04-09)
* Fix privatized eXSpy import. ([#96](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/96)).

## v2.1.0 (2025-03-02)

* Add widgets for `Signal1D.remove_baselines` ([#70](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/70)).
* Add support for python 3.13; drop support for python 3.8 ([#77](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/77)).


## v2.0.3 (2024-10-11)
* Fix test suite after `eXSpy` API changes in [hyperspy/exspy#59](https://github.com/hyperspy/exspy/pull/59) ([#69](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/69))

## v2.0.2 (2024-06-09)
* Fix incorrect library version ([#64](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/64))

## v2.0.1 (2024-05-08)
* Add releasing guide and release script ([#59](https://github.com/hyperspy/hyperspy_gui_traitsui/pull/59)).
* Add `ipympl` dependency as convenience ([#58])(https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/58).
* Fix regression with editable installation ([#55](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/55)).


## v2.0 (2023-11-15)
* Consolidate package metadata in `pyproject.toml` ([#49](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/49)).
* Support HyperSpy 2.0 and set HyperSpy requirement to >=2.0 ([#48](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/48)).

## v1.5.0 (2022-04-26)

* Improve rendering changelog on github and fix hyperlinks in `README.md` ([#41](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/41)).
* Speed up import time by importing submodules lazily and drop support for python 3.6 ([#40](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/40)).
* Add python 3.10 to github CI and update github actions versions ([#42](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/42)).
* Add GUI for the calibration method of signal2D ([#2](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/2))

## v1.4.0 (2021-04-13)

The is a minor release

* Add iterpath to fit component GUI ([#36](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/36)).
* Add support for ipywidgets development version 8.0 ([#35](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/35)).
* Make axes gui compatible with non-unform axis ([#34](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/34)).
* Use GitHub Actions to run the test suite and make release ([#33](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/33)).
* Fix ipywidgets requirement (>=7.0) ([#32](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/32)).
* Improve README.md ([#31](https://github.com/hyperspy/hyperspy_gui_ipywidgets/pull/31)).
