import sys
import threading

from emzon.media.tools import Stream


def test_a_tool_that_complains_a_lot_never_blocks_its_reader():
    """A damaged file makes ffmpeg write more errors than a pipe holds before its output is read."""
    noisy = "import sys; sys.stderr.write('bad ' * 500_000); sys.stderr.flush(); sys.stdout.write('done'); sys.exit(3)"
    seen = {}

    def read():
        with Stream([sys.executable, "-c", noisy]) as tool:
            seen["output"] = tool.stdout.read()
            seen["code"] = tool.wait()
            seen["errors"] = tool.errors()

    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    reader.join(15)
    assert not reader.is_alive(), "the tool and its reader wait for each other"
    assert (seen["output"], seen["code"]) == (b"done", 3)
    assert seen["errors"].startswith("bad bad") and len(seen["errors"]) <= 70_000
