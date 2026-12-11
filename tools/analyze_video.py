"""Print non-destructive OpenCV metadata and representative decode results."""

import argparse
import json
from dataclasses import asdict

from pyroguard.video import inspect_video


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    parser.add_argument("--samples", type=int, default=12)
    args = parser.parse_args()
    info, samples = inspect_video(args.video, args.samples)
    print(json.dumps({"video": asdict(info), "samples": samples}, indent=2))


if __name__ == "__main__":
    main()

