import json
import subprocess
import sys

def get_containers():
    try:
        # Usamos curl contra el socket montado
        result = subprocess.run(
            ["curl", "--silent", "--unix-socket", "/var/run/docker.sock", "http://localhost/v1.41/containers/json?all=1"],
            capture_output=True, text=True, check=True
        )
        return json.loads(result.stdout)
    except Exception as e:
        print(f"Error accediendo al socket de Docker: {e}")
        return None

def analyze_health():
    containers = get_containers()
    if not containers:
        return "⚠️ No se pudo obtener el estado de los contenedores."

    unhealthy = []
    for c in containers:
        state = c.get("State", "").lower()
        status = c.get("Status", "").lower()
        name = c.get("Names", ["Unknown"])[0].strip("/")
        
        # Alerta si no está 'running' o si el status indica problemas
        if state != "running" or "exited" in status or "unhealthy" in status:
            unhealthy.append(f"- *{name}*: {status} ({state})")

    if unhealthy:
        report = "🚨 *Alerta de Infraestructura (Gomex)*\n\nSe han detectado contenedores con problemas:\n" + "\n".join(unhealthy)
        return report
    return "HEARTBEAT_OK"

if __name__ == "__main__":
    print(analyze_health())
