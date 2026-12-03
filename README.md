# ATLAS · Estación de operaciones para un vehículo con ESP32

**Proyecto final de Programación II**<br>
**Integrantes:** Esteban Muñoz Román y Juan Carlos Gil Cadavid

ATLAS permite conducir un vehículo simulado de dos motores y supervisar una salida de bombeo desde un computador. Al arrastrar el joystick, la interfaz envía una orden a la ESP32. La placa evalúa la distancia al obstáculo, decide qué movimiento puede ejecutar y devuelve el resultado. El operador puede contrastar la maniobra en tres lugares: los indicadores de la aplicación, los LED del montaje y el registro de eventos.

**[Abrir el montaje final en Wokwi](https://wokwi.com/projects/482229795251399681) · [Descargar el manual de usuario ilustrado (PDF)](docs/manual-atlas.pdf) · [Consultar el historial del proyecto](https://github.com/emunoz2-code/Proyecto/commits/main/)**

![Puesto de conducción de ATLAS. Los indicadores muestran movimiento, distancia y potencia. Debajo están el joystick y la lectura de la maniobra.](docs/imagenes/conduccion.png)

## Contenido

[Alcance](#alcance) · [Arquitectura](#arquitectura) · [Montaje y conexiones](#montaje-y-conexiones) · [Instalación](#instalación) · [Operación](#operación) · [Comunicación MQTT](#comunicación-mqtt) · [Código fuente](#código-fuente) · [Verificación](#verificación) · [Solución de problemas](#solución-de-problemas) · [Evolución del proyecto](#evolución-del-proyecto)

## Alcance

| Modalidad | De dónde vienen los datos | Qué se puede comprobar |
|---|---|---|
| **Laboratorio local** | Un modelo de Python ejecutado en el computador. Es el modo inicial. | Practicar el mando, simular un obstáculo o un foco térmico, interpretar gráficas y registrar observaciones. Una vez instaladas las dependencias, se puede usar sin abrir Wokwi. |
| **ESP32 en Wokwi** | El firmware en MicroPython recibe órdenes por internet, lee el ultrasónico y el termistor, aplica las salidas y publica su estado. | Comprobar el intercambio en ambos sentidos, el sentido de los motores, la distancia de escena, el relé de la bomba y el pulsador de parada. |

El prototipo representa las señales de tracción con seis LED y la carga de bombeo con un séptimo LED. El termistor mide temperatura local y el ultrasónico mide proximidad. El «foco detectado» indica que ambas lecturas reúnen las condiciones del ejercicio. El alcance académico comprende el circuito virtual y el software de control. Un vehículo físico con motores, agua y protecciones eléctricas requiere una etapa de potencia y validación independientes.

## Arquitectura

~~~mermaid
flowchart LR
    OP["Operador"] --> UI["ATLAS · Python y Flet"]
    UI -->|"Orden, potencia y límites"| MQ["Servidor MQTT"]
    MQ -->|"orden"| ESP["ESP32 · MicroPython"]
    S["HC-SR04, termistor y pulsador"] --> ESP
    ESP --> A["Indicadores de motor y relé"]
    ESP -->|"Movimiento aplicado y lecturas"| MQ
    MQ -->|"estado"| UI
    UI --> DB["Bitácora local · SQLite"]
    LOCAL["Modelo local de conducción y rescate"] -->|"Fuente alternativa"| UI
~~~

1. El operador elige una potencia y mantiene el joystick en la dirección deseada.
2. En modo Wokwi, ATLAS publica la orden con la sesión que recibió de la placa. La ESP32 lee los sensores y comprueba bloqueo, proximidad y vigencia de la orden.
3. La placa aplica las señales de dirección y potencia, actualiza el relé y comunica el movimiento efectivo, la temperatura y la distancia.
4. El panel presenta la respuesta. Por ejemplo, pueden coexistir **40 % solicitado**, **0 % aplicado** y **Detenido** si se alcanzó el margen frontal. La bitácora conserva eventos de operación y la gráfica muestra la evolución de las lecturas.

## Montaje y conexiones

![Esquema de ATLAS con sensores, pulsador, señales de tracción, relé y carga indicadora.](docs/imagenes/conexiones.png)

| Cantidad | Componente en Wokwi | Función |
|---:|---|---|
| 1 | ESP32 DevKit V1 | Ejecuta el firmware y se comunica por Wi-Fi. |
| 1 | HC-SR04 | Proporciona la distancia de referencia al obstáculo. |
| 1 | Módulo de temperatura NTC analógico | Proporciona la lectura térmica a través del convertidor analógico-digital. |
| 1 | Pulsador de parada | Inhibe motores y bomba mientras permanece presionado. |
| 1 | Módulo de relé | Conmuta el indicador de la bomba. |
| 7 | LED (2 verdes y 5 azules) | Dos indican potencia, cuatro dirección y uno el estado de la carga. |
| 7 | Resistencias de 220 Ω | Una en serie con cada LED. |

| Conexión | Cableado del montaje virtual |
|---|---|
| HC-SR04 | VCC a VIN, GND a masa, TRIG a GPIO23, ECHO a GPIO34. |
| NTC | VCC a 3V3, GND a masa, OUT a VP (GPIO36). |
| Pulsador rojo | Entre GPIO13 y GND. La resistencia interna de elevación mantiene la entrada en 1 al soltarlo. |
| Motor izquierdo | GPIO25 = ENA (potencia), GPIO26 = IN1 y GPIO27 = IN2 (sentido). |
| Motor derecho | GPIO14 = ENB (potencia), GPIO18 = IN3 y GPIO19 = IN4 (sentido). |
| Seis indicadores de motor | Cada GPIO pasa por 220 Ω al ánodo de su LED. Cada cátodo va a GND. |
| Relé y carga indicadora | IN a GPIO4, VCC a VIN y GND a masa. COM a 3V3. NO (normalmente abierto) pasa por 220 Ω al ánodo del LED de bomba. Cátodo a GND. NC queda libre. |

En una placa física, la salida ECHO de un HC-SR04 alimentado a 5 V requiere adaptación a 3,3 V. La alimentación de una bomba o un motor real requiere su propio circuito de potencia. El enlace de Wokwi al inicio permite inspeccionar cada componente y cada cable del montaje evaluado.

### Cómo interpretar las salidas

| Maniobra | Indicadores de dirección activos | Potencia |
|---|---|---|
| Avanzar | IN1 e IN3 | Ambos canales al porcentaje aplicado. |
| Retroceder | IN2 e IN4 | Ambos canales al porcentaje aplicado. |
| Girar a la izquierda / derecha | IN2 e IN3 / IN1 e IN4 | Los lados giran en sentidos opuestos. |
| Avanzar o retroceder en diagonal | El mismo par que en avance o retroceso | El lado interior de la curva recibe la mitad de potencia. |
| Detener | Ninguno | ENA y ENB a cero. El relé tiene su propia lógica de rescate. |

## Instalación

**Requisitos.** Computador con Python 3.14 (versión usada en Windows), navegador e internet para la instalación y la comunicación con Wokwi. Git es opcional. La aplicación usa Flet 1.1.2, flet-charts 1.1.2 y paho-mqtt 2.1.0. El simulador ejecuta MicroPython en la ESP32.

1. Descargue el proyecto desde GitHub mediante **Code → Download ZIP** y descomprímalo, o ejecute los siguientes comandos.

~~~shell
git clone https://github.com/emunoz2-code/Proyecto.git
cd Proyecto
~~~

2. Abra PowerShell en la carpeta que contiene `interfaz`. Cree el entorno e instale las dependencias con ese mismo intérprete.

~~~powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r interfaz\requirements.txt
~~~

3. Abra la aplicación. Deberá aparecer el **Puesto de conducción** con el vehículo detenido y el indicador **Simulación local**.

~~~powershell
.\.venv\Scripts\python.exe interfaz\main.py
~~~

4. Para la prueba integrada, abra el **montaje final**, pulse el triángulo verde **Iniciar simulación** y deje la pestaña abierta. En ATLAS entre a **Parámetros → Origen de las lecturas** y active **Usar vehículo Wokwi**. Espere **ESP32 en línea** antes de conducir. [Montaje final](https://wokwi.com/projects/482229795251399681)
5. Coloque el HC-SR04 a **50 cm** y el NTC cerca de **25 °C** desde sus controles en Wokwi. Regrese al **Panel**, avance brevemente y suelte. Compruebe el cambio en los LED y la lectura frontal. Al terminar, suelte el joystick, compruebe **Detenido** y **0 %**, y detenga Wokwi.

**Acceso desde el teléfono.** Conecte el computador y el teléfono a la misma red privada. En lugar de la aplicación de escritorio, ejecute el siguiente comando y abra en el navegador del teléfono la dirección que aparece en la consola. Si la dirección impresa no corresponde al adaptador Wi-Fi, consulte su IPv4 con `ipconfig` y abra `http://IP_DEL_COMPUTADOR:8550`. Mantenga la consola abierta mientras usa la interfaz. Use una sola estación de mando para cada prueba.

~~~powershell
.\.venv\Scripts\python.exe interfaz\movil.py
~~~

**Para reproducir el firmware.** La ruta recomendada es iniciar el proyecto guardado en Wokwi. Para reconstruirlo, cree un proyecto ESP32 con MicroPython y copie los seis archivos Python del montaje y su `diagram.json` al mismo nivel dentro del editor. La placa arranca con `main.py` y se conecta a `Wokwi-GUEST` con contraseña vacía. En la revisión pública `1aa72bd` de GitHub falta el diagrama en `firmware/` y el cliente MQTT figura como `mqtt__simple`. El proyecto final de Wokwi contiene el diagrama y el módulo con su nombre importable, `mqtt_simple.py`.

## Operación

| Vista (escritorio / teléfono) | Acciones principales |
|---|---|
| **Panel / Mando** | Arrastrar el joystick para avanzar, retroceder, girar o describir una diagonal. Soltar para detener. En escritorio, Esc centra el mando. Revisar movimiento, potencia, espacio disponible y gráficas. |
| **Bomberos / Rescate** · [Ver pantalla](docs/imagenes/rescate.png) | Observar la detección y la temperatura. En modo automático, verificar la activación del relé. En modo manual, usar **Encender bomba** o **Apagar bomba** y leer el estado devuelto. |
| **Eventos** · [Ver pantalla](docs/imagenes/eventos.png) | Buscar por mensaje, fecha u hora y filtrar por categoría. Abrir un registro, añadir una nota, seleccionar registros, borrar con confirmación o exportar los resultados desde escritorio. |
| **Parámetros / Ajustes** · [Ver pantalla](docs/imagenes/parametros.png) | Elegir el origen, la potencia solicitada, el límite del 60 %, el margen de parada y los avisos. En el laboratorio local también se pueden modificar la distancia y la disponibilidad del sensor. |

**Conducción.** La potencia inicial es 40 % y la distancia de parada inicial es 8 cm. El margen admite de 2 a 100 cm. Con el limitador activo, la potencia enviada alcanza hasta 60 %. Al desactivarlo, el máximo es 100 %. En Wokwi, al llegar al margen se detiene la aproximación y se permite retroceder si existe una lectura válida. El botón **Bloquear mando** inhibe las salidas remotas hasta usar **Rearmar mando**. Silenciar el aviso o cerrar una ventana conserva la condición que lo originó.

**Distancia de escena.** El HC-SR04 virtual fija la posición inicial del obstáculo. Con `SIMULAR_DESPLAZAMIENTO = True`, el firmware calcula cuánto cambia esa distancia a partir de la maniobra aplicada, su potencia y el tiempo transcurrido. Por eso el deslizador de Wokwi puede seguir en **50 cm** mientras el panel baja a **46 cm**. Avanzar reduce la distancia, retroceder la aumenta y girar sobre el eje la conserva. Un ajuste manual del ultrasónico de al menos 2 cm respecto a su referencia vuelve a situar el obstáculo. En el laboratorio local los giros usan un modelo distinto, con una pared oblicua.

**Rescate.** En Wokwi la ESP32 declara detección cuando coinciden una temperatura **≥ 55 °C** y una distancia frontal **≤ 80 cm**. En automático se activa el relé mientras se cumplen ambas condiciones y el mando está habilitado. En manual el operador solicita el cambio. La línea de estado muestra lo que confirmó la placa. En el laboratorio local, **Simular fuego** genera un foco a 85 °C y la bomba simula su enfriamiento cuando está al alcance. En Wokwi la temperatura la controla el usuario desde el NTC.

**Gráficas.** El eje horizontal representa segundos transcurridos respecto a la lectura más reciente, situada en **0** a la derecha. El eje vertical representa potencia (%) en **Respuesta del mando**, centímetros en **Proximidad frontal** y temperatura (°C) en **Respuesta térmica**. Las ventanas son de 15, 30 o 120 s. El resumen calcula mínimo, media y máximo de la primera serie visible. **Congelar** inmoviliza la gráfica para inspeccionarla mientras la unidad continúa funcionando.

**Bitácora.** Los eventos persisten por usuario en `~/.atlas-operaciones/bitacora.sqlite`. El explorador consulta las 200 entradas más recientes y presenta inicialmente 15. **Guardar CSV** y **Guardar JSON** exportan las coincidencias del filtro, incluidas las que aún no se han desplegado. **Vaciar historial** abarca también registros antiguos y ocultos por filtros. El diálogo indica cuántos se eliminarán. Exporte los registros de interés antes de confirmar.

### Las cuatro vistas en el teléfono

| Mando | Rescate | Eventos | Ajustes |
|:---:|:---:|:---:|:---:|
| [![Mando en el teléfono](docs/imagenes/movil-mando.jpg)](docs/imagenes/movil-mando.jpg) | [![Rescate en el teléfono](docs/imagenes/movil-rescate.jpg)](docs/imagenes/movil-rescate.jpg) | [![Eventos en el teléfono](docs/imagenes/movil-eventos.jpg)](docs/imagenes/movil-eventos.jpg) | [![Ajustes en el teléfono](docs/imagenes/movil-ajustes.jpg)](docs/imagenes/movil-ajustes.jpg) |

Las capturas corresponden al laboratorio local. Toque una imagen para ampliarla. La barra inferior cambia de vista y el indicador superior permite comprobar el origen de los datos antes de enviar una orden.

## Comunicación MQTT

MQTT distribuye mensajes por canales llamados *tópicos*. El servidor de demostración es `broker.emqx.io`, puerto TCP `1883`. Ambos extremos comparten la base `emunoz2/atlas/479614304886635521`. Este texto es el identificador del canal configurado en el software. El enlace al montaje final de Wokwi tiene otro número.

| Tópico (añadido a la base) | Publica → recibe | Contenido |
|---|---|---|
| `/orden` | Interfaz → ESP32 | `orden`, `potencia` (%), `margen` (cm), `sesion` y banderas `automatico`, `bomba`, `bloqueo`. |
| `/estado` | ESP32 → interfaz | `sesion`, `estado`, `potencia` aplicada, `distancia` de escena, `sensor_cm` del ultrasónico, `modelo_wokwi`, `temperatura` (°C), `automatico`, `bomba`, `detectado` y `paro`. |

La placa genera una sesión al conectarse. La interfaz toma ese valor del estado y lo devuelve en sus órdenes. La placa comprueba nombre de maniobra, tipos, rangos y sesión antes de actuar. El control renueva órdenes aproximadamente cada 0,1 s y la placa informa aproximadamente cada 0,3 s. Los mensajes se transmiten con QoS 0 y sin retención. La pérdida de una orden aislada puede compensarse con la siguiente actualización.

Si pasan más de **900 ms** sin una orden válida, el firmware lleva motores y relé a reposo. La aplicación considera reciente la telemetría durante **1,5 s**. La sesión descarta órdenes antiguas. El servidor público carece de autenticación de operador y el enlace usa TCP sin cifrado. Esta configuración corresponde a una demostración con una sola unidad.

## Código fuente

| Ubicación | Responsabilidad |
|---|---|
| [interfaz/main.py](interfaz/main.py) | Punto de entrada de escritorio, navegación, joystick, avisos y coordinación de lecturas y órdenes. |
| [interfaz/movil.py](interfaz/movil.py) | Inicia la misma aplicación en un servidor web para la red local. |
| [interfaz/enlace.py](interfaz/enlace.py) | Cliente MQTT. Valida el estado recibido y envía órdenes con la sesión vigente. |
| [interfaz/vehiculo.py](interfaz/vehiculo.py) y [incendio.py](interfaz/incendio.py) | Modelos locales de conducción, distancia y rescate. El vehículo también registra eventos. |
| [interfaz/tendencias.py](interfaz/tendencias.py), [paneles.py](interfaz/paneles.py) y [estilos.py](interfaz/estilos.py) | Series temporales, componentes visuales y aspecto de la aplicación. |
| [interfaz/eventos.py](interfaz/eventos.py) | Consulta de SQLite, notas, selección, eliminación y exportación. |
| [interfaz/requirements.txt](interfaz/requirements.txt) y [assets](interfaz/assets/) | Versiones de las dependencias, logotipo e icono. |
| [firmware/main.py](firmware/main.py) y [remoto.py](firmware/remoto.py) | Arranque en MicroPython, Wi-Fi, lectura de sensores, aplicación de órdenes y publicación de estado. |
| [firmware/control.py](firmware/control.py) | Validación de órdenes, conversión del NTC, reglas de parada y bombeo, modelo de distancia. |
| [firmware/motores.py](firmware/motores.py) y [sensor.py](firmware/sensor.py) | Control de los canales izquierdo y derecho y medición de distancia mediante el tiempo de eco. |
| `mqtt_simple.py` y `diagram.json` en el [montaje final](https://wokwi.com/projects/482229795251399681) | Cliente MQTT de MicroPython y definición exacta del circuito. |
| [docs/](docs/) | Manual ilustrado y material gráfico de esta entrega. |

## Verificación

**Comprobaciones realizadas el 2 de diciembre de 2026.** Se cotejaron los seis módulos Python y el diagrama del proyecto final guardado en Wokwi con sus equivalentes locales. Coinciden el contenido de los módulos y las conexiones del circuito. Se abrieron las cuatro vistas de la interfaz de escritorio para obtener las capturas del manual.

En una prueba de integración en el computador se ejecutaron el cliente MQTT de la interfaz y el ciclo del firmware con un servidor MQTT local. Las entradas y salidas de la placa se sustituyeron por dispositivos de prueba. Con el ultrasónico fijo en 50 cm, se recibieron **46,4 cm** durante una diagonal de avance y **51,8 cm** después de retroceder. La distancia permaneció estable al detenerse. También se comprobó el estado de la bomba en automático y manual, la prioridad del pulsador y la parada por vencimiento de las órdenes. Los valores puntuales dependen de cuánto dure cada maniobra.

### Prueba de aceptación en el montaje en línea

Esta secuencia permite al evaluador comprobar la red pública y el simulador desde su propio equipo. Los resultados de la columna derecha son los criterios que debe observar durante esa ejecución.

| Paso | Acción | Resultado esperado |
|---:|---|---|
| 1 | Iniciar Wokwi con 50 cm y 25 °C. Activar la fuente remota. | **ESP32 en línea**, temperatura cercana a 25 °C, vehículo detenido y relé apagado. |
| 2 | A 40 %, avanzar brevemente, soltar y retroceder. | IN1/IN3 durante el avance e IN2/IN4 durante el retroceso. La distancia baja, queda estable al soltar y luego aumenta. |
| 3 | Ordenar avance en diagonal y después girar sobre el eje. | En diagonal el lado interior recibe media potencia. En el giro puro cambian los sentidos y se conserva la distancia de escena. |
| 4 | Con margen de 8 cm, colocar el obstáculo a 6 cm e intentar avanzar. Luego retroceder. | Potencia aplicada cero al intentar avanzar. Con el mando habilitado, el retroceso permite recuperar espacio. |
| 5 | Con el vehículo detenido a 50 cm, seleccionar automático y subir el NTC a 65 °C. Después bajarlo a 25 °C. | Se encienden el indicador de carga y la confirmación de bomba. Ambos se desactivan al bajar la temperatura. |
| 6 | En manual, solicitar bomba encendida. Mantener presionado el botón rojo de Wokwi. | La telemetría indica paro y las salidas de tracción y bombeo quedan inactivas mientras se mantiene presionado. |
| 7 | Durante una maniobra, interrumpir las órdenes manteniendo la simulación en marcha. | El firmware detiene las salidas al vencer el plazo de la última orden válida. Al restablecer la comunicación, comprobar el estado antes de volver a conducir. |
| 8 | Añadir una nota en Eventos y exportar la categoría Nota desde escritorio. | El archivo contiene la fecha, la categoría y el texto de la observación. |

El resultado registrado corresponde al banco local. Quedan pendientes de validación la secuencia completa en una sesión con el servidor público y el comportamiento sobre hardware físico.

## Solución de problemas

| Síntoma | Qué revisar |
|---|---|
| La aplicación no abre o falta un módulo. | Ejecute la instalación y el arranque con el mismo intérprete de la carpeta `.venv`. Compruebe que abrió la carpeta que contiene `interfaz/requirements.txt`. |
| Aparece **Esperando telemetría**. | Compruebe que Wokwi está ejecutándose, que la fuente remota está activa y que la red permite MQTT por el puerto 1883. Si la consola indica reintentos, espere la reconexión. Compruebe que ambos extremos tengan la misma base MQTT. |
| Wokwi indica que falta `mqtt_simple`. | Use el montaje final guardado o compruebe que el archivo se llama exactamente `mqtt_simple.py` y está junto a `main.py`. |
| Cambia el mando, pero la distancia parece fija. | Observe **Distancia frontal** en ATLAS. Compruebe que se aplica potencia y que la maniobra es de avance o retroceso. En el firmware final el deslizador del ultrasónico conserva la referencia inicial. |
| El vehículo permanece detenido. | Suelte el joystick. Revise el paro rojo, el bloqueo del mando, la vigencia de la señal, la lectura del sensor, la potencia y el margen. Ante un obstáculo cercano, retroceda para ganar espacio. |
| La bomba no se activa o la temperatura no baja. | En automático se necesitan las dos condiciones de detección. En manual revise bloqueo, paro y confirmación. En Wokwi, modifique el NTC directamente para ensayar el enfriamiento. |
| El teléfono no llega a la interfaz. | Inicie `movil.py`, use la IPv4 del computador, compruebe la misma red y permita el acceso al puerto 8550 en la red privada. |
| No aparece un registro en pantalla o en el archivo. | Quite el filtro y la búsqueda. El explorador y la exportación trabajan sobre los 200 eventos recientes. Para elegir una carpeta de destino, exporte desde escritorio. |

## Evolución del proyecto

| Hito | Evidencia en GitHub |
|---|---|
| Organización del firmware del parcial 2 | [2505bde · Organizar el firmware del parcial 2 en su carpeta](https://github.com/emunoz2-code/Proyecto/commit/2505bde) |
| Incorporación del joystick, el desplazamiento y el modo bomberos | [11f6a0f · Agregar el joystick, la distancia en movimiento y el modo bomberos](https://github.com/emunoz2-code/Proyecto/commit/11f6a0f) |
| Integración de las dos partes en la rama principal | [b7ad2fe · Reunir el firmware y la interfaz en main](https://github.com/emunoz2-code/Proyecto/commit/b7ad2fe) |
| Mejora del puesto de operación, la telemetría y el historial | [688bd5c · Mejorar el panel de control, las gráficas y el historial](https://github.com/emunoz2-code/Proyecto/commit/688bd5c) |

La observación recibida en los parciales 2 y 3 se centró en la presentación profesional del README. Esta revisión reúne la arquitectura, el cableado, el procedimiento reproducible de instalación, los criterios de aceptación y un manual ilustrado para quien opera el sistema por primera vez.

**Material de consulta:** [montaje inicial del parcial 2](https://wokwi.com/projects/479614304886635521) · [montaje de la entrega integrada](https://wokwi.com/projects/482229795251399681) · [repositorio de referencia para la organización de la documentación](https://github.com/Soros6999/monitor-celo-leche-esp32).
