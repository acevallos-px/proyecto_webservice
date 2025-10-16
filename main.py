from fastapi import FastAPI, Request
from datetime import datetime
from zoneinfo import ZoneInfo
import geoip2.database

app = FastAPI()
reader = geoip2.database.Reader("GeoLite2-City.mmdb")

country_timezones = {
    "CO":"America/Bogota",
    "MX":"America/Mexico_City",
    "PE":"America/Lima",
    "AR":"America/Argentina/Buenos_Aires",
    "CL":"America/Santiago",
    "EC":"America/Guayaquil",
    "VE":"America/Caracas",
}

@app.get("/")
async def root():
    return {
            "Saludo":"Hola Test"
        }

@app.get("/time/{country_code}")
async def time(country_code: str):
    code = country_code.upper()
    timezone = country_timezones.get(code) if None else "UTC"
    info_timezone = ZoneInfo(timezone)
    return {"time":datetime.now(info_timezone)}

@app.get("/infoDevice")
async def infoDevice(request: Request):
    clientIP = request.client.host
    navegator = request.headers.get('user-agent', 'Desconocido')
    data = {}

    if clientIP is None or not clientIP:
        data = {"error": "No se pudo obtener la IP del cliente"}

    elif clientIP.startswith(("10.", "192.168.", "172.")) or clientIP in ("127.0.0.1", "::1"):
        data = {"error": "No se puede geolocalizar desde el servidor con IP local/privada"}

    else:
        try:
            response = reader.city(clientIP)

            country = response.country.name
            city = response.city.name
            timezone = response.location.time_zone if None else "UTC"
            info_timezone = ZoneInfo(timezone)

            data = {
                "country": country,
                "city": city,
                "timezone": timezone,
                "time": datetime.now(info_timezone)
            }
        except Exception:
            data = {"error": "IP no encontrada en la base de datos de redes"}

    return {
            "ip": clientIP,
            "navegator": navegator,
            "dataUser": data
        }