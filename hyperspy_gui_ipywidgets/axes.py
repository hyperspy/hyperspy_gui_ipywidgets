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


import ipywidgets
import numpy as np
import weakref

from hyperspy_gui_ipywidgets.utils import labelme, add_display_arg, set_title_container
from link_traits import link


def _supports_navigation_dimensions(axes_manager):
    return (
        axes_manager is not None
        and hasattr(axes_manager, "navigation_dimensions")
        and "navigation_dimensions_changed" in dir(axes_manager.events)
    )


def _disconnect_navigation_dimensions_event(axes_manager, callback):
    event = axes_manager.events.navigation_dimensions_changed
    if callback in event.connected:
        event.disconnect(callback)


class _NavigationDimensionControls:
    """Checkbox controls linked to ``AxesManager.navigation_dimensions``."""

    def __init__(self, axes_manager, axes):
        self.axes_manager = axes_manager
        self.supported = _supports_navigation_dimensions(axes_manager) and bool(axes)
        self.checkboxes = []
        self._syncing = False
        if not self.supported:
            return
        for index in range(len(axes)):
            checkbox = ipywidgets.Checkbox(
                value=False,
                indent=False,
                tooltip=(
                    "Use this navigation axis for arrow-key navigation. "
                    "Select up to two axes: the lower axis controls ←/→ "
                    "and the higher controls ↑/↓."
                ),
                layout=ipywidgets.Layout(width="auto"),
            )
            checkbox.observe(self._make_observer(index), names="value")
            self.checkboxes.append(checkbox)
        state_ref = weakref.ref(self)

        def _on_navigation_dimensions_changed():
            state = state_ref()
            if state is not None:
                state.sync()

        self._event_callback = _on_navigation_dimensions_changed
        axes_manager.events.navigation_dimensions_changed.connect(
            self._event_callback, []
        )
        self._event_callback_ref = weakref.finalize(
            self.checkboxes[0],
            _disconnect_navigation_dimensions_event,
            axes_manager,
            self._event_callback,
        )
        self.sync()

    def _make_observer(self, index):
        def observer(change):
            if self._syncing:
                return
            self._update_selection(index, change["new"])

        return observer

    def _set_checked(self, index, value):
        previous = self._syncing
        self._syncing = True
        try:
            self.checkboxes[index].value = value
        finally:
            self._syncing = previous

    def _update_selection(self, index, selected):
        dimensions = list(self.axes_manager.navigation_dimensions)
        if selected:
            if index in dimensions:
                return
            if len(dimensions) >= 2:
                self._set_checked(index, False)
                return
            dimensions.append(index)
            dimensions.sort()
        else:
            if index not in dimensions:
                return
            if len(dimensions) <= 1:
                self._set_checked(index, True)
                return
            dimensions.remove(index)
        self.axes_manager.navigation_dimensions = tuple(dimensions)
        self.sync()

    def sync(self):
        if not self.supported or self._syncing:
            return
        dimensions = self.axes_manager.navigation_dimensions
        self._syncing = True
        try:
            for index, checkbox in enumerate(self.checkboxes):
                selected = index in dimensions
                if checkbox.value != selected:
                    checkbox.value = selected
                if selected:
                    direction = "←/→" if index == dimensions[0] else "↑/↓"
                else:
                    direction = ""
                if checkbox.description != direction:
                    checkbox.description = direction
                disabled = (len(dimensions) == 2 and not selected) or (
                    len(dimensions) == 1 and selected
                )
                if checkbox.disabled != disabled:
                    checkbox.disabled = disabled
        finally:
            self._syncing = False

    def disconnect(self):
        if self.supported:
            _disconnect_navigation_dimensions_event(
                self.axes_manager, self._event_callback
            )
            self._event_callback_ref.detach()


@add_display_arg
def ipy_navigation_sliders(obj, **kwargs):
    return get_ipy_navigation_sliders(obj, **kwargs)


def get_ipy_navigation_sliders(
    obj, in_accordion=False, random_position_button=False, **kwargs
):
    continuous_update = ipywidgets.Checkbox(True, description="Continuous update")
    wdict = {}
    wdict["continuous_update"] = continuous_update
    axes = list(obj)
    axes_manager = axes[0].axes_manager if axes else None
    navigation_controls = _NavigationDimensionControls(axes_manager, axes)
    widgets = []
    for i, axis in enumerate(obj):
        axis_dict = {}
        wdict["axis{}".format(i)] = axis_dict
        iwidget = ipywidgets.IntSlider(
            min=0, max=axis.size - 1, readout=True, description="index"
        )
        link((continuous_update, "value"), (iwidget, "continuous_update"))
        link((axis, "index"), (iwidget, "value"))
        if hasattr(axis, "scale"):
            vwidget = ipywidgets.BoundedFloatText(
                min=axis.low_value,
                max=axis.high_value,
                step=axis.scale,
                description="value",
                # readout_format=".lf"
            )
        else:
            vwidget = ipywidgets.BoundedFloatText(
                min=0,
                max=axis.size - 1,
                # step=1,
                disabled=True,
                description="value",
            )
        link((continuous_update, "value"), (vwidget, "continuous_update"))
        link((axis, "value"), (vwidget, "value"))
        link((axis, "high_value"), (vwidget, "max"))
        link((axis, "low_value"), (vwidget, "min"))
        if hasattr(axis, "scale"):
            link((axis, "scale"), (vwidget, "step"))
        name = ipywidgets.Label(str(axis), layout=ipywidgets.Layout(width="15%"))
        units = ipywidgets.Label(layout=ipywidgets.Layout(width="5%"))
        link((axis, "name"), (name, "value"))
        link((axis, "units"), (units, "value"))
        row = [name, iwidget, vwidget, units]
        if navigation_controls.supported:
            focus = navigation_controls.checkboxes[i]
            row.insert(0, focus)
            axis_dict["arrow_focus"] = focus
        bothw = ipywidgets.HBox(row)
        # labeled_widget = labelme(str(axis), bothw)
        widgets.append(bothw)
        axis_dict["value"] = vwidget
        axis_dict["index"] = iwidget
        axis_dict["units"] = units

    if random_position_button:
        random_nav_position = ipywidgets.Button(
            description="Set random navigation position.",
            tooltip="Set random navigation position, useful to check the "
            "method parameters.",
            layout=ipywidgets.Layout(width="auto"),
        )

        def _random_navigation_position_fired(b):
            am = obj[0].axes_manager
            index = np.random.randint(0, am._max_index)
            am.indices = np.unravel_index(index, tuple(am._navigation_shape_in_array))[
                ::-1
            ]

        random_nav_position.on_click(_random_navigation_position_fired)

        wdict["random_nav_position_button"] = random_nav_position
        widgets.append(random_nav_position)

    widgets.append(continuous_update)
    box = ipywidgets.VBox(widgets)
    if in_accordion:
        box = ipywidgets.Accordion((box,))
        set_title_container(box, ["Navigation sliders"])
    return {"widget": box, "wdict": wdict}


@add_display_arg
def _get_axis_widgets(obj, arrow_focus=None):
    widgets = []
    wd = {}
    if arrow_focus is not None:
        widgets.append(arrow_focus)
        wd["arrow_focus"] = arrow_focus
    name = ipywidgets.Text()
    widgets.append(labelme(ipywidgets.Label("Name"), name))
    link((obj, "name"), (name, "value"))
    wd["name"] = name

    size = ipywidgets.IntText(disabled=True)
    widgets.append(labelme("Size", size))
    link((obj, "size"), (size, "value"))
    wd["size"] = size

    index_in_array = ipywidgets.IntText(disabled=True)
    widgets.append(labelme("Index in array", index_in_array))
    link((obj, "index_in_array"), (index_in_array, "value"))
    wd["index_in_array"] = index_in_array
    if obj.navigate:
        index = ipywidgets.IntSlider(min=0, max=obj.size - 1)
        widgets.append(labelme("Index", index))
        link((obj, "index"), (index, "value"))
        wd["index"] = index

        value = ipywidgets.FloatSlider(
            min=obj.low_value,
            max=obj.high_value,
        )
        wd["value"] = value
        widgets.append(labelme("Value", value))
        link((obj, "value"), (value, "value"))
        link((obj, "high_value"), (value, "max"))
        link((obj, "low_value"), (value, "min"))
        if hasattr(obj, "scale"):
            link((obj, "scale"), (value, "step"))

    units = ipywidgets.Text()
    widgets.append(labelme("Units", units))
    link((obj, "units"), (units, "value"))
    wd["units"] = units

    if hasattr(obj, "scale"):
        scale = ipywidgets.FloatText()
        widgets.append(labelme("Scale", scale))
        link((obj, "scale"), (scale, "value"))
        wd["scale"] = scale

    if hasattr(obj, "offset"):
        offset = ipywidgets.FloatText()
        widgets.append(labelme("Offset", offset))
        link((obj, "offset"), (offset, "value"))
        wd["offset"] = offset

    if "_expression" in obj.__dict__.keys():
        expression = ipywidgets.Text(disabled=True)
        widgets.append(labelme("Expression", expression))
        link((obj, "_expression"), (expression, "value"))
        wd["expression"] = expression
        for i in range(len(obj.parameters_list)):
            parameter = ipywidgets.FloatText()
            widgets.append(labelme(obj.parameters_list[i], parameter))
            link((obj, obj.parameters_list[i]), (parameter, "value"))
            wd["parameter"] = parameter
        if hasattr(obj.x, "scale"):
            scale = ipywidgets.FloatText()
            widgets.append(labelme("x scale", scale))
            link((obj.x, "scale"), (scale, "value"))
            wd["scale"] = scale
        if hasattr(obj.x, "offset"):
            offset = ipywidgets.FloatText()
            widgets.append(labelme("x offset", offset))
            link((obj.x, "offset"), (offset, "value"))
            wd["offset"] = offset

    return {"widget": ipywidgets.VBox(widgets), "wdict": wd}


@add_display_arg
def ipy_axes_gui(obj, **kwargs):
    wdict = {}
    nav_widgets = []
    sig_widgets = []
    navigation_axes = list(obj.navigation_axes)
    navigation_controls = _NavigationDimensionControls(obj, navigation_axes)
    i = 0
    for axis in navigation_axes:
        arrow_focus = (
            navigation_controls.checkboxes[i] if navigation_controls.supported else None
        )
        wd = _get_axis_widgets(axis, display=False, arrow_focus=arrow_focus)
        nav_widgets.append(wd["widget"])
        wdict["axis{}".format(i)] = wd["wdict"]
        i += 1
    for j, axis in enumerate(obj.signal_axes):
        wd = _get_axis_widgets(axis, display=False)
        sig_widgets.append(wd["widget"])
        wdict["axis{}".format(i + j)] = wd["wdict"]
    nav_accordion = ipywidgets.Accordion(nav_widgets)
    sig_accordion = ipywidgets.Accordion(sig_widgets)
    nav_titles = [f"Axis {i}" for i in range(obj.navigation_dimension)]
    set_title_container(nav_accordion, nav_titles)
    sig_titles = [
        f"Axis {j + obj.navigation_dimension + 1}" for j in range(obj.signal_dimension)
    ]
    set_title_container(sig_accordion, sig_titles)

    tabs = ipywidgets.HBox([nav_accordion, sig_accordion])
    return {
        "widget": tabs,
        "wdict": wdict,
    }
