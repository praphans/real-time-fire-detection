# User guide

1. Install dependencies and place compatible fire/smoke weights at
   `models/fire_smoke.pt`.
2. Launch PyroGuard. If `Security-Fire.mp4` and the model exist, the dashboard
   opens the video and starts detection automatically.
3. The main screen displays boxes, class labels, confidence, FPS, latency,
   event history, and alarm status.
4. Use **Pause**, **Acknowledge**, or **Restart** when needed. High-confidence
   fire events are shown as **Critical Fire Warning**.
5. Optional custom video, camera/RTSP, and model selection are available from
   the three-dot menu; normal operation does not require them.

Events are stored locally in `%LOCALAPPDATA%\PyroGuard\events.json`. Alerts use the local
`mixkit-classic-alarm-995.wav` file through Windows `winsound` asynchronously
and are rate-limited. Acknowledgement stops the current alarm and suppresses
further alarms until the next start.

