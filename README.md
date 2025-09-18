# TCP Reader API (FastAPI)

Servicio **FastAPI** que levanta un **servidor TCP asíncrono** para recibir mensajes XML, extraer el campo `UserString` y **registrarlo en un CSV**, además de exponer un endpoint HTTP para consultar el último payload recibido.

## ✨ Características
- Servidor TCP no bloqueante con `asyncio`.
- Filtro de IP permitida.
- Persistencia en `registros.csv` con ID autoincremental, fecha y hora (zona `America/Monterrey`).
- API HTTP con FastAPI y endpoint `GET /data` para consultar el último dato.
- Listo para Docker y Docker Compose.
- Pruebas automatizadas con `pytest`/`httpx` y CI en GitHub Actions.

## 📁 Estructura sugerida del repo
```
.
├── prueba_docker.py
├── registros.csv                 # (se crea/actualiza en runtime)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── .editorconfig
├── .env.example
├── tests/
│   └── test_app.py
├── .github/
│   └── workflows/
│       └── ci.yml
├── SECURITY.md
├── CONTRIBUTING.md
└── LICENSE
```

> Nota: si prefieres una estructura por paquete (por ejemplo `app/main.py`), dime y la reordeno en un solo paso.

## ⚙️ Variables de entorno
- `TCP_IP`: IP donde escuchar el socket, por defecto `0.0.0.0`.
- `TCP_PORT`: puerto TCP, por defecto `2000`.

Se puede usar un archivo `.env` (no se sube al repo) a partir de **`.env.example`**.

## ▶️ Ejecución local (sin Docker)
```bash
python -m venv .venv
source .venv/bin/activate  # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn prueba_docker:app --host 0.0.0.0 --port 8000 --reload
```
- API: `http://localhost:8000/docs`
- Endpoint: `GET /data`

## 🐳 Docker
### Build & run
```bash
docker build -t tcp-reader .
docker run --rm -p 8000:8000 -e TCP_IP=0.0.0.0 -e TCP_PORT=2000 tcp-reader
```
### Docker Compose
```bash
docker compose up --build
```
*(Ajusta los puertos en `docker-compose.yml` si es necesario.)*

## 🔌 Probar el socket TCP (ejemplo)
Con `netcat` o `telnet`, envía un XML válido:
```bash
printf '<Root><UserString>Hola desde TCP</UserString></Root>' | nc 127.0.0.1 2000
```
Luego consulta:
```bash
curl http://localhost:8000/data
```

## 🧪 Pruebas
```bash
pytest -q
```

## 🔒 Seguridad
- El servidor TCP **solo acepta** tráfico desde la IP permitida. Revisa/ajusta esa validación según tu entorno.
- Evita subir archivos sensibles (.env, llaves, etc.).

## 🚀 CI con GitHub Actions
Este repo incluye **`.github/workflows/ci.yml`** que instala dependencias y corre `pytest` en cada *push/PR* a `main`. Cuando publiques en GitHub, el badge se verá así (reemplaza `ORG/REPO`):
```
![CI](https://github.com/ORG/REPO/actions/workflows/ci.yml/badge.svg)
```

---

### Licencia
MIT © 2025 Josué Manuel Reyes García
