"""Modo ATLAS. Los LED y el relé muestran las salidas en Wokwi."""
import network, time, ujson, os
from machine import Pin, ADC
from ubinascii import hexlify
from mqtt_simple import MQTTClient, MQTTException
from motores import Motores
from sensor import SensorDistancia
from control import EscenaWokwi, FocoWokwi, salidas, valida, temperatura_ntc

BROKER = "broker.emqx.io"
BASE = "emunoz2/atlas/479614304886635521"
SIMULAR_DESPLAZAMIENTO = True  # Solo Wokwi; en una placa física usa False.

def iniciar():
    escena = EscenaWokwi()
    foco = FocoWokwi()
    motores = Motores()
    rele = Pin(4, Pin.OUT, value=0)
    sensor = SensorDistancia(trig=23, echo=34)
    ntc = ADC(Pin(36))
    ntc.atten(ADC.ATTN_11DB)
    ntc.width(ADC.WIDTH_12BIT)
    alto = Pin(13, Pin.IN, Pin.PULL_UP)
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    while True:
        cliente = None
        try:
            if not wifi.isconnected():
                wifi.connect("Wokwi-GUEST", "")
                for _ in range(60):
                    if wifi.isconnected(): break
                    time.sleep_ms(200)
                if not wifi.isconnected(): raise OSError("WiFi")
            sesion = hexlify(os.urandom(8)).decode()
            orden = dict(orden="detener", potencia=0, margen=8, bloqueo=True, bomba=False, automatico=True)
            recibido = None
            def mensaje(t, raw):
                nonlocal orden, recibido
                try:
                    d = ujson.loads(raw)
                    if valida(d) and d.get("sesion") == sesion:
                        orden, recibido = d, time.ticks_ms()
                except (ValueError, TypeError): pass
            cliente = MQTTClient(b"atlas-" + sesion.encode(), BROKER, keepalive=15)
            cliente.set_callback(mensaje)
            cliente.connect(timeout=8)
            cliente.subscribe((BASE+"/orden").encode())
            print("MQTT conectado; enviando estado")
            estado, potencia = "detener", 0
            bomba = False
            anterior = time.ticks_ms()
            ultimo = None
            while True:
                cliente.check_msg()
                sensor_cm = sensor.leer_cm()
                ahora = time.ticks_ms()
                dt = max(0, min(time.ticks_diff(ahora, anterior), 200)) / 1000
                anterior = ahora
                cm = (escena.actualizar(sensor_cm, estado, potencia, dt, orden["margen"])
                      if SIMULAR_DESPLAZAMIENTO else sensor_cm)
                temp = temperatura_ntc(ntc.read())
                if SIMULAR_DESPLAZAMIENTO:
                    temp = foco.actualizar(temp, cm, bomba, orden, dt)
                vivo = recibido is not None and time.ticks_diff(time.ticks_ms(), recibido) <= 900
                paro = not alto.value()
                estado,potencia,bomba,detectado = salidas(orden,cm,temp,vivo and not paro)
                if SIMULAR_DESPLAZAMIENTO and foco.soltar_manual:
                    bomba = False
                motores.aplicar(estado,potencia)
                rele.value(int(bomba))
                if ultimo is None or time.ticks_diff(time.ticks_ms(), ultimo) >= 300:
                    cliente.publish((BASE+"/estado").encode(), ujson.dumps(dict(sesion=sesion,
                        estado=estado,potencia=potencia,distancia=cm,temperatura=temp,
                        sensor_cm=sensor_cm, modelo_wokwi=SIMULAR_DESPLAZAMIENTO,
                        automatico=orden["automatico"],bomba=bomba,detectado=detectado,paro=paro,
                        extinguido=foco.extinguido, soltar_manual=foco.soltar_manual)).encode())
                    ultimo = time.ticks_ms()
                time.sleep_ms(45)
        except (OSError, MQTTException) as error:
            print("Reintentando enlace:",error)
        finally:
            motores.detener()
            rele.value(0)
            if cliente:
                try: cliente.disconnect()
                except OSError: pass
        time.sleep(1)
