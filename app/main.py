import asyncio
import random

from fastapi import FastAPI, HTTPException
from opentelemetry import metrics, trace

app = FastAPI()

# Membuat tarce dan metric untuk span/metric manual.
tracer = trace.get_tracer(__name__)
meter = metrics.get_meter(__name__)
predict_counter = meter.create_counter(
    "app.predictions", description="Jumlah prediksi yang dijalankan"
)


@app.get("/")
async def root():
    return {"status": "ok"}

@app.get("/predict")
async def predict(fail: bool = False):
    # Span manual (child span otomatis milik FastAPI)
    with tracer.start_as_current_span("preprocess") as span:
        span.set_attribute("input.size", 640)
        await asyncio.sleep(random.uniform(0.01, 0.05))

    with tracer.start_as_current_span("run_inference") as span:
        span.set_attribute("model.name", "yolov8n")
        await asyncio.sleep(random.uniform(0.05, 0.3))
        if fail or random.random() < 0.1:
            err = RuntimeError("inference gagal")
            span.record_exception(err)
            span.set_status(trace.Status(trace.StatusCode.ERROR, str(err)))
            predict_counter.add(1, {"model.name": "yolov8n", "result": "error"})
            raise HTTPException(status_code=500, detail="inference gagal")

    predict_counter.add(1, {"model.name": "yolov8n", "result": "ok"})
    return {"label": "car", "confidence": round(random.uniform(0.7, 0.99), 2)}
