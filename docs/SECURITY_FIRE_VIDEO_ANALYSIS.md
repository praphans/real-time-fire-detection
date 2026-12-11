# Security-Fire.mp4 analysis

## Input safety

`Security-Fire.mp4` was preserved in place and is excluded from Git by
`.gitignore`. No frames were extracted by this analysis or published in the
documentation. Temporary samples used for visual review were stored outside
the repository.

## Video metadata

The file is an MP4 container. Its `ftyp` header identifies ISO Base Media File
Format with `avc1` compatibility. Direct MP4-box inspection and OpenCV report:

| Property | Observed value |
| --- | --- |
| File size | 18,580,505 bytes |
| Video codec | H.264/AVC (`h264` / `avc1`) |
| Resolution | 1280 x 720 |
| Nominal frame rate | 29.970 FPS |
| OpenCV reported frame count | 9,459 |
| Sequentially decoded frames | 9,456 |
| Decoded duration | 315.515 seconds (about 5:15.5) |
| Audio track | Present; 44,100 Hz media timescale |

Sequential decoding completed without an intermediate read failure. The final
three positions reported by the container are an end-of-file metadata overrun;
the final representative sample was recovered at decoded frame 9,455. Frames
are BGR, three 8-bit channels at the OpenCV API boundary.

## Representative scene review

Twelve temporary samples were reviewed at approximately equal intervals:

- Beginning: indoor camera-locker/stair scene with no obvious fire in the first
  sample; a small bright flame is visible near the lower-right area in later
  early samples.
- Early-to-middle: small flame becomes visible near the lower-right camera
  view, followed by increasing smoke and a larger visible flame.
- Middle-to-late: dense smoke and bright flame dominate the camera view; the
  scene becomes very dark/low-light and later transitions to a blue end screen.
- Potential false-positive regions: cabinet, stair, bright reflections, and
  low-light highlights require caution because they resemble smoke/fire to a
  detector at low confidence.

These are qualitative observations from representative frames, not annotated
ground truth. The temporary review images are not part of the repository.

## Reproducible analysis command

```powershell
.\.venv\Scripts\python.exe tools\analyze_video.py .\Security-Fire.mp4 --samples 12
```

## Status

**COMPLETED** - metadata, sequential decoding, representative sampling, and
qualitative scene review are recorded. Quantitative accuracy still requires
frame-level ground-truth annotations, which are not supplied with the video.

