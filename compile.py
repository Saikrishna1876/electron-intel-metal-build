"""Run Ninja with time left to hand compiled objects to the next Mac."""
import os
import signal
import subprocess
import time


def main():
    part = int(os.environ["PART"])
    seconds = int(os.environ["BUILD_DEADLINE"]) - time.time()
    if part == 1:
        seconds = min(seconds, 15 * 60)  # Test a real handoff early.
    if seconds <= 0:
        raise SystemExit("No compile time left after setup")

    command = ["autoninja", "-C", "out/Testing", "electron:electron_dist_zip"]
    build = subprocess.Popen(command, start_new_session=True)
    try:
        result = build.wait(timeout=seconds)
    except subprocess.TimeoutExpired:
        os.killpg(build.pid, signal.SIGINT)
        if build.wait(timeout=120) == 0:
            return
    else:
        raise SystemExit(result)

    counters = subprocess.check_output(["ccache", "--print-stats"], text=True)
    stats = dict(line.split() for line in counters.splitlines())
    if int(stats["cache_miss"]) == 0:
        raise SystemExit("No new cacheable compilations")
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        print("resume=yes", file=output)


if __name__ == "__main__":
    main()
