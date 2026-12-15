"""Run the whole hourly job: collect, build, voice. Schedule with cron at :55 each hour."""
import sys

import build
import collect
import voice

only = sys.argv[1] if len(sys.argv) > 1 else None
collect.main(only)
build.main(only)
voice.main(only)
