#!/usr/bin/env python3
"""
=============================================================================
QOSQOPASS & TOURS (COSITUC) - SIMULADOR IOT DE TORNIQUETE EN GARITA
=============================================================================
Publica telemetria y eventos de acceso en tiempo real a AWS IoT Core via MQTT.
Tema MQTT: cosituc/garita/telemetria
=============================================================================
"""

import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path
import sys

from awsiot import mqtt_connection_builder
from awscrt import mqtt

ENDPOINT = "alrte4gvtkxro-ats.iot.us-east-1.amazonaws.com"
CLIENT_ID = "cosituc-garita-torniquete-wsl"
TOPIC = "cosituc/garita/telemetria"

BASE_DIR = Path(__file__).resolve().parent.parent
CERT_DIR = BASE_DIR / "garita" / "certificados"

CERTIFICATE = CERT_DIR / "device.pem.crt"
PRIVATE_KEY = CERT_DIR / "private.pem.key"
ROOT_CA = CERT_DIR / "AmazonRootCA1.pem"

PARQUES = ["Sacsayhuaman", "Ollantaytambo", "Pisac", "Chinchero", "Moray"]
TURISTAS = ["Carlos Mendoza", "Elena Rostova", "Maria Garcia", "John Smith", "Pierre Dubois", "Akira Tanaka"]

def main():
    total_mensajes = 8
    print("=" * 70)
    print(" COSITUC - TELEMETRÍA EN VIVO A AWS IOT CORE (MQTT)")
    print(f" Endpoint: {ENDPOINT}")
    print(f" Tema MQTT: {TOPIC}")
    print("=" * 70)

    if not CERTIFICATE.exists() or not PRIVATE_KEY.exists():
        print(f"[ERROR] No se encontraron certificados en {CERT_DIR}")
        sys.exit(1)

    print("[INFO] Conectando a AWS IoT Core mediante mTLS (Certificados X.509)...")
    connection = mqtt_connection_builder.mtls_from_path(
        endpoint=ENDPOINT,
        cert_filepath=str(CERTIFICATE),
        pri_key_filepath=str(PRIVATE_KEY),
        ca_filepath=str(ROOT_CA),
        client_id=CLIENT_ID,
        clean_session=False,
        keep_alive_secs=30,
    )

    connect_future = connection.connect()
    connect_future.result()
    print("\033[92m[CONECTADO]\033[0m Conexión segura establecida con AWS IoT Core.")
    print(f"[INFO] Transmitiendo {total_mensajes} eventos de acceso a los parques...\n")

    for i in range(1, total_mensajes + 1):
        parque = random.choice(PARQUES)
        turista = random.choice(TURISTAS)
        codigo_qr = f"BTC-{random.randint(10000000, 99999999)}"
        estado = "PERMITIDO" if i % 4 != 0 else "DENEGADO_DUPLICADO"

        payload = {
            "dispositivo_id": f"torniquete-{parque.lower()}-01",
            "secuencia": i,
            "sitio_arqueologico": parque,
            "turista": turista,
            "codigo_qr": codigo_qr,
            "estado_acceso": estado,
            "aforo_actual": random.randint(30, 180),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "sistema": "COSITUC-Cloud-IoT"
        }

        json_data = json.dumps(payload, indent=2)
        connection.publish(
            topic=TOPIC,
            payload=json_data,
            qos=mqtt.QoS.AT_LEAST_ONCE
        )

        ts = datetime.now().strftime("%H:%M:%S")
        if estado == "PERMITIDO":
            print(f"\033[94m[{ts}]\033[0m Evento #{i} -> \033[92m[{estado}]\033[0m Turista: {turista} | Sitio: {parque} | QR: {codigo_qr}")
        else:
            print(f"\033[94m[{ts}]\033[0m Evento #{i} -> \033[91m[{estado}]\033[0m INTENTO DE REINGRESO DETECTADO en {parque}")

        time.sleep(2)

    print("\n" + "=" * 70)
    print("\033[92m[FINALIZADO]\033[0m Todos los eventos de garita fueron transmitidos a AWS IoT Core.")
    print("=" * 70)

    disconnect_future = connection.disconnect()
    disconnect_future.result()

if __name__ == "__main__":
    main()
