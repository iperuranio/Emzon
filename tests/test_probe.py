from pathlib import Path

import pytest

from emzon.media.probe import ProbeError, parse_probe

SHADOWPLAY = {
    "streams": [
        {"codec_type": "video", "codec_name": "h264", "width": 2560, "height": 1440,
         "avg_frame_rate": "60/1", "r_frame_rate": "60/1"},
        {"codec_type": "audio", "codec_name": "aac", "channels": 2},
        {"codec_type": "audio", "codec_name": "aac", "channels": 1, "tags": {"title": "Mic"}},
    ],
    "format": {"duration": "300.016667"},
}


def test_reads_video_and_every_audio_track():
    clip = parse_probe(SHADOWPLAY, Path("clip.mp4"))
    assert clip.duration == pytest.approx(300.016667)
    assert clip.fps == 60
    assert (clip.width, clip.height, clip.video_codec) == (2560, 1440, "h264")
    assert [(t.position, t.channels, t.title) for t in clip.audio] == [(0, 2, None), (1, 1, "Mic")]


def test_ntsc_frame_rates_stay_exact():
    data = {**SHADOWPLAY, "streams": [{**SHADOWPLAY["streams"][0], "avg_frame_rate": "60000/1001"}]}
    assert parse_probe(data, Path("clip.mp4")).fps == pytest.approx(59.94, abs=0.01)


def test_cover_art_is_not_the_video():
    data = {"streams": [{"codec_type": "video", "disposition": {"attached_pic": 1}}], "format": {"duration": "5"}}
    with pytest.raises(ProbeError):
        parse_probe(data, Path("song.mp3"))


def test_a_sound_opens_without_a_video_even_with_cover_art():
    data = {
        "streams": [
            {"codec_type": "audio", "codec_name": "mp3", "channels": 2},
            {"codec_type": "video", "codec_name": "mjpeg", "width": 600, "height": 600, "disposition": {"attached_pic": 1}},
        ],
        "format": {"duration": "8.9"},
    }
    clip = parse_probe(data, Path("horn.mp3"))
    assert not clip.has_video and clip.duration == 8.9
    assert clip.codec == "mp3" and len(clip.audio) == 1
    assert parse_probe(SHADOWPLAY, Path("clip.mp4")).has_video


def test_a_sound_without_a_length_is_measured():
    data = {"streams": [{"codec_type": "audio", "codec_name": "flac"}], "format": {}}
    assert parse_probe(data, Path("piped.flac"), measure=lambda: 12.5).duration == 12.5
    with pytest.raises(ProbeError):
        parse_probe(data, Path("piped.flac"), measure=lambda: 0.0)
    with pytest.raises(ProbeError):
        parse_probe({"streams": SHADOWPLAY["streams"], "format": {}}, Path("clip.mp4"), measure=lambda: 12.5)


def test_a_video_whose_codec_has_no_name_is_still_a_video():
    data = {**SHADOWPLAY, "streams": [{"codec_type": "video", "width": 640, "height": 360}]}
    assert parse_probe(data, Path("odd.avi")).has_video


def test_missing_duration_is_an_error():
    data = {"streams": SHADOWPLAY["streams"], "format": {}}
    with pytest.raises(ProbeError):
        parse_probe(data, Path("clip.mp4"))
