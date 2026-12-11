# Model requirements and training

PyroGuard does not invent or bundle model weights. It accepts Ultralytics
weights (`.pt`) whose class map contains `fire` or `flame` and `smoke`. Generic
COCO YOLO weights are rejected because they cannot detect these classes.

For a production model, use a legally licensed dataset with bounding-box
annotations for fire/flame and smoke. Record the dataset source, license,
class mapping, train/validation split, image resolution, and evaluation
metrics alongside the weights. Train with small-object augmentation and hard
negative scenes (lamps, sunsets, steam, fog, dust, and orange reflections).

## Validated model used for the current video run

The runtime validation used `rabahdev/fire-smoke-yolov8n` from Hugging Face,
file `best.pt`, downloaded to the ignored local path
`models/fire_smoke.pt`. Its model card identifies YOLOv8n fine-tuned on the
D-Fire dataset, with classes `smoke` and `fire`, and reports test-set mAP50
0.754 and mAP50-95 0.430. The published model is licensed AGPL-3.0; review
that license before distributing a bundled application.

Source: <https://huggingface.co/rabahdev/fire-smoke-yolov8n>

These published benchmark values are not a substitute for validation on
`Security-Fire.mp4`; the video-specific observations are recorded separately.

