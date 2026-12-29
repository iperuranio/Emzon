# Third-party software

Emzon is released under the GNU General Public License v3.0 (see `LICENSE`). The Windows build bundles:

| Component | Version | License | Source |
| --- | --- | --- | --- |
| FFmpeg (ffmpeg, ffprobe and their libraries) | 9.0.2, full shared build by Gyan Doshi | GPL-3.0-or-later | https://ffmpeg.org, build: https://github.com/GyanD/codexffmpeg/releases/tag/9.0.2 |
| libmpv | build 20260925 by shinchiro | GPL-2.0-or-later | https://github.com/mpv-player/mpv, build: https://github.com/shinchiro/mpv-winbuild-cmake/releases/tag/20260925 |
| Qt for Python (PySide6) | 6.12.0 | LGPL-3.0 | https://www.qt.io/qt-for-python |
| python-mpv | 1.0.8 | GPL-2.0-or-later or LGPL-2.1-or-later | https://github.com/jaseg/python-mpv |
| NumPy | 2.5.4 | BSD-3-Clause | https://numpy.org |
| Send2Trash | 2.1.0 | BSD-3-Clause | https://github.com/arsenetar/send2trash |
| Geist and Geist Mono | variable fonts from Google Fonts | SIL Open Font License 1.1 | https://github.com/vercel/geist-font |

The download page in `site/` also uses Gabarito (SIL Open Font License 1.1, https://github.com/naipefoundry/gabarito); its licence is in `site/fonts/OFL.txt`.

Exact copies of the FFmpeg and libmpv archives used by the build are attached to the `vendor-1` release of this repository.
