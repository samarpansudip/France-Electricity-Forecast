from fastapi import FastAPI

app = FastAPI(title="France electricity forecast")


@app.get("/health")
def health():
    return {"status": "ok"}