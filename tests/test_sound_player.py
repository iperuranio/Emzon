"""A sound played by the real libmpv, on a silent output: where it says it is while paused."""

import shutil
import subprocess
import time

import pytest

FFMPEG = shutil.which("ffmpeg")


@pytest.fixture
def player(qt_app, tmp_path):
    if not FFMPEG:
        pytest.skip("needs ffmpeg")
    try:
        from emzon.player.mpv_widget import MpvWidget
    except OSError:
        pytest.skip("needs libmpv")
    sound = tmp_path / "sound.wav"
    subprocess.run([FFMPEG, "-v", "error", "-f", "lavfi", "-i", "sine=duration=6", str(sound)], check=True)
    cover = tmp_path / "cover.png"
    subprocess.run([FFMPEG, "-v", "error", "-f", "lavfi", "-i", "color=red:size=64x64", "-frames:v", "1", str(cover)], check=True)
    subprocess.run([FFMPEG, "-v", "error", "-i", str(sound), "-i", str(cover), "-map", "0:a", "-map", "1:v", "-c:v", "copy",
                    "-disposition:v", "attached_pic", str(tmp_path / "covered.mp3")], check=True)
    widget = MpvWidget()
    widget.player["ao"] = "null"
    ready = []
    widget.loaded.connect(lambda: ready.append(True))
    widget.open(sound, 1, [1.0], 0.0, video=False)
    wait(qt_app, lambda: ready)
    yield widget
    widget.shutdown()


def wait(app, condition, limit=5.0):
    until = time.monotonic() + limit
    while not condition():
        assert time.monotonic() < until, "nothing happened in time"
        app.processEvents()
        time.sleep(0.01)


def run_for(app, seconds):
    until = time.monotonic() + seconds
    wait(app, lambda: time.monotonic() >= until)


def test_cover_art_is_never_played_as_a_picture(qt_app, player, tmp_path):
    ready = []
    player.player["audio-display"] = "embedded-first"
    player.loaded.connect(lambda: ready.append(True))
    player.open(tmp_path / "covered.mp3", 1, [1.0], 0.0, video=False)
    wait(qt_app, lambda: ready and player.player.track_list)
    pictures = [track for track in player.player.track_list if track["type"] == "video"]
    assert pictures, "the test file has no cover"
    assert not any(track.get("selected") for track in pictures)


def test_only_the_end_of_the_file_counts_as_ended(qt_app, player):
    player.set_paused(False)
    run_for(qt_app, 0.3)
    player.set_paused(True)
    run_for(qt_app, 0.2)
    assert not player.ended
    player.seek(5.7)
    run_for(qt_app, 0.2)
    assert not player.ended, "the last moments are still to be heard"
    player.set_paused(False)
    wait(qt_app, lambda: player.paused)
    wait(qt_app, lambda: player.ended)
    player.seek(1.0)
    assert not player.ended


def test_what_mpv_still_had_to_say_is_ignored_after_closing(qt_app, player):
    player.set_paused(False)
    time.sleep(0.2)
    player.shutdown()
    qt_app.processEvents()
    player._on_pause(True)
    player._on_time(1.0)


def test_a_paused_sound_stays_where_it_was_put(qt_app, player):
    heard = []
    player.set_paused(False)
    run_for(qt_app, 0.6)
    player.set_paused(True)
    run_for(qt_app, 0.1)
    player.time_changed.connect(heard.append)
    player.seek(4.0)
    run_for(qt_app, 0.3)
    assert all(t == pytest.approx(4.0, abs=0.01) for t in heard), heard
    assert player.time == pytest.approx(4.0, abs=0.01)


def test_a_sound_goes_on_from_where_it_was_put_and_stops_at_its_end(qt_app, player):
    heard = []
    player.set_paused(False)
    run_for(qt_app, 0.3)
    player.set_paused(True)
    player.seek(5.0)
    player.time_changed.connect(lambda t: heard.append((time.monotonic(), t)))
    player.set_paused(False)
    wait(qt_app, lambda: player.paused)
    run_for(qt_app, 0.2)
    assert 4.95 < heard[0][1] < 5.5
    assert heard[-1][1] == pytest.approx(6.0, abs=0.05)
    drifts = [(later[1] - earlier[1]) - (later[0] - earlier[0]) for earlier, later in zip(heard, heard[1:])]
    assert max(map(abs, drifts)) < 0.12, "the playhead stops or leaps on the way to the end"


def test_a_playing_sound_moves_the_playhead_smoothly_and_only_forward(qt_app, player):
    heard = []
    player.set_paused(False)
    run_for(qt_app, 0.3)
    player.time_changed.connect(lambda t: heard.append((time.monotonic(), t)))
    run_for(qt_app, 1.0)
    player.set_paused(True)
    assert len(heard) > 20, "mpv alone says it about ten times a second"
    steps = [later[1] - earlier[1] for earlier, later in zip(heard, heard[1:])]
    assert min(steps) >= 0
    assert heard[-1][1] - heard[0][1] == pytest.approx(heard[-1][0] - heard[0][0], abs=0.06)
