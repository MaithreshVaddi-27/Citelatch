import os

# Disable the native uploader before ONNX Runtime starts its background worker.
os.environ.setdefault("ORT_DISABLE_TELEMETRY", "1")
