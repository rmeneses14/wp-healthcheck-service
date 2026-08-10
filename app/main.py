"""
Microservicio de healthcheck para WordPress.

Expone endpoints que verifican si un sitio WordPress (u otro sitio web)
está respondiendo. Pensado para correr como contenedor detrás de Nginx
en la ruta /api/wp-health/.
"""
import os
import time
import httpx
from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI(title="WordPress Healthcheck", version="1.0.0")

# La URL a monitorear se pasa por variable de entorno, así el mismo
# contenedor sirve para cualquier sitio sin recompilar la imagen.
TARGET_URL = os.getenv("TARGET_URL", "http://LAMP.orb.local/")
TIMEOUT_SECONDS = float(os.getenv("TIMEOUT_SECONDS", "5"))


@app.get("/")
def root():
    """Info básica del servicio."""
    return {
        "service": "wp-healthcheck",
        "monitoring": TARGET_URL,
        "endpoints": ["/health", "/check", "/live"],
    }


@app.get("/live")
def liveness():
    """Liveness del propio microservicio (¿estoy yo vivo?)."""
    return {"status": "alive"}


@app.get("/check")
def check_target():
    """
    Verifica si el sitio objetivo (WordPress) está arriba.
    Devuelve estado, código HTTP y latencia.
    """
    start = time.perf_counter()
    try:
        with httpx.Client(timeout=TIMEOUT_SECONDS, follow_redirects=True) as client:
            resp = client.get(TARGET_URL)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

        is_up = resp.status_code < 500
        return JSONResponse(
            status_code=200 if is_up else 503,
            content={
                "target": TARGET_URL,
                "up": is_up,
                "http_status": resp.status_code,
                "latency_ms": elapsed_ms,
            },
        )
    except httpx.RequestError as exc:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
        return JSONResponse(
            status_code=503,
            content={
                "target": TARGET_URL,
                "up": False,
                "error": type(exc).__name__,
                "detail": str(exc),
                "latency_ms": elapsed_ms,
            },
        )


@app.get("/health")
def health():
    """
    Health del microservicio para orquestadores. Combina liveness propia
    con el estado del objetivo, pero SIEMPRE responde 200 si el servicio
    en sí funciona (para no confundir 'yo caído' con 'target caído').
    """
    return {"status": "healthy", "monitoring": TARGET_URL}
