# wp-healthcheck-service

Microservicio FastAPI que monitorea si un sitio WordPress está arriba.

## Endpoints

| Ruta      | Qué hace                                                   |
|-----------|------------------------------------------------------------|
| `/`       | Info del servicio y qué está monitoreando                  |
| `/live`   | Liveness del propio microservicio                          |
| `/check`  | Verifica el sitio objetivo: up/down, código HTTP, latencia |
| `/health` | Health para orquestadores                                  |

## Configuración (variables de entorno)

| Variable          | Default                  | Descripción                    |
|-------------------|--------------------------|--------------------------------|
| `TARGET_URL`      | `http://LAMP.orb.local/` | Sitio a monitorear             |
| `TIMEOUT_SECONDS` | `5`                      | Timeout de la verificación     |

## Probar local

```bash
docker build -t wp-healthcheck .
docker run -p 8000:8000 -e TARGET_URL=http://LAMP.orb.local/ wp-healthcheck
curl http://localhost:8000/check
```

Respuesta ejemplo de `/check`:

```json
{ "target": "http://LAMP.orb.local/", "up": true, "http_status": 200, "latency_ms": 12.4 }
```

## Deploy

Este repo se despliega con el Proyecto 2 de Ansible (deploy-microservicios),
que lo clona, construye la imagen y lo enruta bajo Nginx en `/api/wp-health/`.
