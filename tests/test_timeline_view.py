"""Where things sit on the timeline, with a video above the sound and with a sound alone."""

import pytest

from emzon.timeline import view as timeline_view
from emzon.timeline.model import Timeline
from emzon.timeline.view import TimelineView, Track


@pytest.fixture
def make_view(qt_app):
    made = []

    def make(tracks: int, has_video: bool, height: int, duration: float = 8.9) -> TimelineView:
        view = TimelineView()
        view.set_content(Timeline(duration, 100.0), [Track(f"{n}") for n in range(tracks)], None, None, has_video)
        view.resize(1200, height)
        made.append(view)
        return view

    yield make
    for view in made:
        view.deleteLater()
    qt_app.processEvents()


def test_a_sound_alone_fills_the_height_it_is_given(make_view):
    view = make_view(1, has_video=False, height=780)
    assert view._lanes_bottom() == pytest.approx(780 - timeline_view.PAD_BOTTOM)
    assert view._lane_top(0) == view._video_top()


def test_the_tracks_of_a_sound_share_the_height(make_view):
    view = make_view(3, has_video=False, height=780)
    first, second, third = (view._lane_top(n) for n in range(3))
    assert second - first == pytest.approx(third - second)
    assert view._lanes_bottom() == pytest.approx(780 - timeline_view.PAD_BOTTOM)


def test_lanes_never_shrink_below_the_size_of_their_controls(make_view):
    view = make_view(4, has_video=False, height=100)
    assert view._lane_height() == timeline_view.LANE_H
    assert view.minimumSizeHint().height() >= view._lanes_bottom()


def test_with_a_video_the_lanes_keep_their_height(make_view):
    view = make_view(2, has_video=True, height=780)
    assert view._lane_height() == timeline_view.LANE_H
    assert view._lane_top(0) == view._video_top() + timeline_view.VIDEO_H + timeline_view.LANE_GAP


@pytest.mark.parametrize("duration", [8.4, 8.05, 8.9, 300.0, 301.0])
def test_no_time_label_runs_into_the_end_of_the_file(make_view, duration):
    view = make_view(1, has_video=False, height=780, duration=duration)
    end = view._x(duration)
    labels = view._ruler_labels()
    assert labels
    assert all(right <= end - timeline_view.NAME_ROOM for _left, right, _text in labels)


@pytest.mark.parametrize("duration", [6_000.0, 10_800.0, 36_000.0])
def test_time_labels_of_a_long_sound_never_overlap(make_view, duration):
    view = make_view(1, has_video=False, height=600, duration=duration)
    view.resize(664, 600)
    labels = view._ruler_labels()
    assert labels and labels[0][0] >= view._x(0.0) + timeline_view.NAME_ROOM
    assert all(left > before for (_l, before, _t), (left, _r, _s) in zip(labels, labels[1:]))


def test_a_new_file_ends_the_drag_of_the_old_one(make_view):
    view = make_view(1, has_video=False, height=600)
    view._drag = "scrub"
    view._edge_timer.start()
    view.set_content(Timeline(300.0), [Track("a")], None, None, True)
    assert not view.scrubbing and not view._edge_timer.isActive()
