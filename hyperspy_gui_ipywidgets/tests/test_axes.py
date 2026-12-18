# -*- coding: utf-8 -*-
# Copyright 2007-2026 The HyperSpy developers
#
# This file is part of  HyperSpy.
#
# HyperSpy is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# HyperSpy is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with  HyperSpy.  If not, see <http://www.gnu.org/licenses/#GPL>.


import numpy as np
import pytest

import hyperspy.api as hs
from hyperspy.axes import AxesManager
from hyperspy_gui_ipywidgets.tests.utils import KWARGS


requires_navigation_dimensions = pytest.mark.skipif(
    not hasattr(AxesManager, "navigation_dimensions"),
    reason="requires the HyperSpy development version with navigation_dimensions",
)


def check_axis_attributes(axes_manager, widgets_dict, index, attributes):
    for attribute in attributes:
        assert widgets_dict["axis{}".format(index)][attribute].value == getattr(
            axes_manager[index], attribute
        )


class TestAxes:
    def setup_method(self, method):
        self.s = hs.signals.Signal1D(np.empty((2, 3, 4)))
        am = self.s.axes_manager
        am[0].scale = 0.5
        am[0].name = "a"
        am[0].units = "eV"
        am[1].scale = 1000
        am[1].name = "b"
        am[1].units = "meters"
        am[2].scale = 5
        am[2].name = "c"
        am[2].units = "e"
        am.indices = (2, 1)

    def test_navigation_sliders(self):
        s = self.s
        am = self.s.axes_manager
        wd = s.axes_manager.gui_navigation_sliders(**KWARGS)["ipywidgets"]["wdict"]
        check_axis_attributes(
            axes_manager=am,
            widgets_dict=wd,
            index=0,
            attributes=("value", "index", "units"),
        )
        check_axis_attributes(
            axes_manager=am,
            widgets_dict=wd,
            index=1,
            attributes=("value", "index", "units"),
        )
        wd["axis0"]["value"].value = 1.5
        am[0].units = "cm"
        check_axis_attributes(
            axes_manager=am,
            widgets_dict=wd,
            index=0,
            attributes=("value", "index", "units"),
        )

    def test_axes_manager_gui(self):
        s = self.s
        am = self.s.axes_manager
        wd = s.axes_manager.gui(**KWARGS)["ipywidgets"]["wdict"]
        check_axis_attributes(
            axes_manager=am,
            widgets_dict=wd,
            index=0,
            attributes=(
                "value",
                "index",
                "units",
                "index_in_array",
                "name",
                "size",
                "scale",
                "offset",
            ),
        )
        check_axis_attributes(
            axes_manager=am,
            widgets_dict=wd,
            index=1,
            attributes=(
                "value",
                "index",
                "units",
                "index_in_array",
                "name",
                "size",
                "scale",
                "offset",
            ),
        )
        check_axis_attributes(
            axes_manager=am,
            widgets_dict=wd,
            index=2,
            attributes=("units", "index_in_array", "name", "size", "scale", "offset"),
        )
        wd["axis0"]["value"].value = 1.5
        wd["axis0"]["name"].name = "parrot"
        wd["axis0"]["offset"].name = -1
        wd["axis0"]["scale"].name = 1e-10
        wd["axis0"]["units"].value = "cm"
        check_axis_attributes(
            axes_manager=am,
            widgets_dict=wd,
            index=0,
            attributes=(
                "value",
                "index",
                "units",
                "index_in_array",
                "name",
                "size",
                "scale",
                "offset",
            ),
        )


def test_non_uniform_axes():
    import hyperspy.axes

    if not hasattr(hyperspy.axes, "UniformDataAxis"):
        pytest.skip("HyperSpy version doesn't support non-uniform axis")

    dict0 = {
        "scale": 1.0,
        "size": 2,
    }
    dict1 = {
        "expression": "a / (x+b)",
        "a": 1240,
        "b": 1,
        "size": 3,
        "name": "plumage",
        "units": "beautiful",
    }
    dict2 = {"axis": np.arange(4), "name": "norwegianblue", "units": "ex"}
    dict3 = {
        "expression": "a / (x+b)",
        "a": 1240,
        "b": 1,
        "x": dict2,
        "name": "pushing up",
        "units": "the daisies",
    }
    s = hs.signals.Signal1D(np.empty((3, 2, 4, 4)), axes=[dict0, dict1, dict2, dict3])
    s.axes_manager[0].navigate = False

    am = s.axes_manager
    wd = s.axes_manager.gui(**KWARGS)["ipywidgets"]["wdict"]
    check_axis_attributes(
        axes_manager=am,
        widgets_dict=wd,
        index=0,
        attributes=(
            "name",
            "units",
            "size",
            "index",
            "value",
            "index_in_array",
        ),
    )
    check_axis_attributes(
        axes_manager=am,
        widgets_dict=wd,
        index=2,
        attributes=("name", "units", "size", "index_in_array"),
    )
    check_axis_attributes(
        axes_manager=am,
        widgets_dict=wd,
        index=3,
        attributes=("name", "units", "size", "index_in_array"),
    )
    s.axes_manager.gui_navigation_sliders(**KWARGS)
    check_axis_attributes(
        axes_manager=am,
        widgets_dict=wd,
        index=0,
        attributes=(
            "name",
            "units",
            "size",
            "index",
            "value",
            "index_in_array",
        ),
    )
    check_axis_attributes(
        axes_manager=am,
        widgets_dict=wd,
        index=2,
        attributes=("name", "units", "size", "index_in_array"),
    )
    check_axis_attributes(
        axes_manager=am,
        widgets_dict=wd,
        index=3,
        attributes=("name", "units", "size", "index_in_array"),
    )


@requires_navigation_dimensions
def test_navigation_sliders_arrow_focus_controls():
    s = hs.signals.Signal1D(np.zeros((2, 3, 4, 5)))
    am = s.axes_manager
    wd = s.axes_manager.gui_navigation_sliders(**KWARGS)["ipywidgets"]["wdict"]
    focus = [wd[f"axis{i}"]["arrow_focus"] for i in range(3)]
    assert [(w.value, w.description, w.disabled) for w in focus] == [
        (True, "←/→", False),
        (True, "↑/↓", False),
        (False, "", True),
    ]

    focus[1].value = False
    assert am.navigation_dimensions == (0,)
    assert [(w.value, w.description, w.disabled) for w in focus] == [
        (True, "←/→", True),
        (False, "", False),
        (False, "", False),
    ]

    focus[2].value = True
    assert am.navigation_dimensions == (0, 2)
    assert [(w.value, w.description, w.disabled) for w in focus] == [
        (True, "←/→", False),
        (False, "", True),
        (True, "↑/↓", False),
    ]

    focus[0].value = False
    assert am.navigation_dimensions == (2,)
    assert focus[2].description == "←/→"
    assert focus[2].disabled is True
    assert focus[0].disabled is False

    am.navigation_dimensions = (1, 2)
    assert [(w.value, w.description, w.disabled) for w in focus] == [
        (False, "", True),
        (True, "←/→", False),
        (True, "↑/↓", False),
    ]


@requires_navigation_dimensions
def test_axes_manager_gui_arrow_focus_controls():
    s = hs.signals.Signal1D(np.zeros((2, 3, 4, 5)))
    am = s.axes_manager
    wd = s.axes_manager.gui(**KWARGS)["ipywidgets"]["wdict"]
    assert wd["axis0"]["arrow_focus"].description == "←/→"
    assert wd["axis1"]["arrow_focus"].description == "↑/↓"
    assert "arrow_focus" not in wd["axis3"]
    wd["axis0"]["arrow_focus"].value = False
    assert am.navigation_dimensions == (1,)
    assert wd["axis1"]["arrow_focus"].description == "←/→"
