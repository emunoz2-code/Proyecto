"""Reglas compartidas por el ciclo de control remoto (sin dependencias de placa)."""
from math import log

DIRECCIONES = ("detener", "avanzar", "retroceder", "izquierda", "derecha",
               "avanzar derecha", "avanzar izquierda", "retroceder derecha", "retroceder izquierda")

def temperatura_ntc(raw):
    if not 0 < raw < 4095:
        return None
    return round(1 / (log(raw / (4095 - raw)) / 3950 + 1 / 298.15) - 273.15, 1)

def salidas(orden, cm, temperatura, habilitado):
    caliente = temperatura is not None and temperatura >= 55
    detectado = caliente and cm is not None and cm <= 80
    estado = orden["orden"]
    if (not habilitado or orden["bloqueo"] or cm is None or not orden["potencia"]
            or (cm <= orden["margen"] and not estado.startswith("retroceder"))):
        estado = "detener"
    bomba = habilitado and not orden["bloqueo"] and (
        detectado if orden["automatico"] else orden["bomba"])
    return estado, orden["potencia"] if estado != "detener" else 0, bool(bomba), bool(detectado)

def valida(d):
    return (isinstance(d, dict) and d.get("orden") in DIRECCIONES
            and type(d.get("potencia")) is int and 0 <= d["potencia"] <= 100
            and type(d.get("margen")) is int and 2 <= d["margen"] <= 100
            and all(type(d.get(k)) is bool for k in ("automatico", "bomba", "bloqueo")))

class FocoWokwi:
    """El NTC fija el foco inicial. Solo el montaje virtual simula el enfriamiento."""
    def __init__(self):
        self.referencia = None
        self.temperatura = None
        self.extinguido = False
        self.soltar_manual = False

    def actualizar(self, ntc, cm, bomba_anterior, orden, dt):
        if orden["automatico"] or not orden["bomba"]:
            self.soltar_manual = False
        if ntc is None:
            self.referencia = self.temperatura = None
            self.extinguido = False
        elif self.referencia is None or abs(ntc - self.referencia) >= 1:
            self.referencia = self.temperatura = ntc
            self.extinguido = False
        elif self.extinguido:
            self.temperatura = max(25, self.temperatura - 10 * dt)
        elif bomba_anterior and cm is not None and cm <= 80 and self.temperatura >= 55:
            self.temperatura -= 10 * dt
            if self.temperatura < 55:
                self.extinguido = True
                self.soltar_manual = not orden["automatico"] and orden["bomba"]
        return self.temperatura

class EscenaWokwi:
    """La distancia del widget fija la escena. Las salidas aplicadas mueven el carro virtual."""
    FACTORES = {"avanzar": -1, "retroceder": 1, "avanzar izquierda": -0.75,
                "avanzar derecha": -0.75, "retroceder izquierda": 0.75,
                "retroceder derecha": 0.75}

    def __init__(self):
        self.referencia = None
        self.distancia = None

    def actualizar(self, sensor_cm, estado_anterior, potencia_anterior, dt, margen):
        if sensor_cm is None:
            self.referencia = self.distancia = None
        elif self.referencia is None or abs(sensor_cm - self.referencia) >= 2:
            # Un cambio manual significativo en el ultrasónico coloca un nuevo obstáculo.
            self.referencia = self.distancia = sensor_cm
        else:
            delta = self.FACTORES.get(estado_anterior, 0) * 30 * potencia_anterior / 100 * dt
            if delta < 0:
                self.distancia = max(min(self.distancia, margen), self.distancia + delta)
            else:
                self.distancia = min(400, self.distancia + delta)
        return self.distancia
