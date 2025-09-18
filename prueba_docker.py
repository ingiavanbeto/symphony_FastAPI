import asyncio
from fastapi import FastAPI
from contextlib import asynccontextmanager
from typing import Optional, Tuple
import xml.etree.ElementTree as ET
import os
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import csv

TCP_IP = os.getenv("TCP_IP", "0.0.0.0")
TCP_PORT = int(os.getenv("TCP_PORT", "2000"))
BUFFER_SIZE = 256

latest_data: Optional[str] = None
user_string: Optional[str] = None

def registrar_texto_csv(texto: str, archivo: str = "registros.csv") -> int:
    ruta = Path(archivo)
    campos = ["id", "fecha", "hora", "texto"]

    siguiente_id = 1
    if ruta.exists() and ruta.stat().st_size > 0:
        with ruta.open("r", newline="", encoding="utf-8") as f:
            lector = csv.DictReader(f)
            ultimo_id = 0
            for fila in lector:
                try:
                    ultimo_id = int(fila.get("id", 0))
                except (TypeError, ValueError):
                    pass
            siguiente_id = ultimo_id + 1

    ahora = datetime.now(ZoneInfo("America/Monterrey"))
    fila = {
        "id": siguiente_id,
        "fecha": ahora.date().isoformat(),
        "hora": ahora.time().replace(microsecond=0).isoformat(),
        "texto": texto,
    }

    escribir_encabezado = not (ruta.exists() and ruta.stat().st_size > 0)
    with ruta.open("a", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=campos)
        if escribir_encabezado:
            escritor.writeheader()
        escritor.writerow(fila)
    return siguiente_id

async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    global latest_data, user_string
    peer: Tuple[str, int] = writer.get_extra_info("peername")
    ip_remota = peer[0] if isinstance(peer, tuple) else str(peer)
    print(f"[INFO] Conexión entrante de {ip_remota}")
    try:
        if ip_remota != "10.10.10.92":
            print(f"[WARN] IP no permitida: {ip_remota}. Cerrando conexión.")
            writer.close()
            await writer.wait_closed()
            return
        data = await reader.read(BUFFER_SIZE)
        if not data:
            print("[WARN] Conexión cerrada por el cliente sin datos.")
            writer.close()
            await writer.wait_closed()
            return
        msg = data.decode("utf-8", errors="ignore")
        latest_data = msg
        try:
            root = ET.fromstring(msg)
            node = root.find("UserString")
            user_string = node.text if node is not None else None
            registrar_texto_csv(user_string)
            print(f"[RECEIVED] {latest_data} .... {user_string}")
        except ET.ParseError as e:
            print(f"[ERROR] XML inválido: {e}. Payload: {msg!r}")
            user_string = None
    except Exception as e:
        print(f"[ERROR] en handle_client: {e}")
    finally:
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass

@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"[INFO] Iniciando servidor TCP asíncrono en {TCP_IP}:{TCP_PORT}...")
    server = await asyncio.start_server(handle_client, TCP_IP, TCP_PORT)
    print("[INFO] TCP listo. Aceptando conexiones...")

    serve_task = asyncio.create_task(server.serve_forever())
    try:
        yield
    finally:
        print("[INFO] Deteniendo servidor TCP...")
        server.close()
        await server.wait_closed()
        serve_task.cancel()
        print("[INFO] Conexión TCP detenida correctamente.")

app = FastAPI(title="TCP Reader API", lifespan=lifespan)

@app.get("/data")
async def get_data():
    if latest_data is not None:
        return {"status": "ok", "data": latest_data, "string": user_string}
    return {"status": "no_data", "message": "Aún no se ha recibido ningún dato."}