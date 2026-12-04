# ATLAS · Control de tracción y bombeo de un vehículo con ESP32

**Universidad Tecnológica de Pereira** · Proyecto final de Programación II

**Docente:** Juan Pablo Tabares Cardona<br>
**Integrantes:** Esteban Muñoz Román y Juan Carlos Gil Cadavid

ATLAS permite conducir un vehículo de rescate simulado y comprobar desde el computador qué maniobra ejecutó la ESP32.

1. **Controla la tracción** con un joystick de ocho direcciones y un margen de parada ajustable a partir de la distancia frontal.
2. **Activa la bomba** por orden manual o al combinar la temperatura del termistor con la proximidad medida en el montaje.
3. **Confirma la operación por MQTT**: la placa devuelve movimiento, potencia, temperatura y estado del relé. La estación presenta las lecturas y registra los eventos.

**[Abrir el montaje final en Wokwi](https://wokwi.com/projects/482229795251399681) · [Descargar el manual de usuario ilustrado (PDF)](docs/manual-atlas.pdf) · [Consultar el historial del proyecto](https://github.com/emunoz2-code/Proyecto/commits/main/)**

| Carpeta | Qué contiene | Etapa |
|---|---|---|
| [interfaz/](interfaz/) | Estación de operaciones en Python y Flet para escritorio y navegador. | Parcial 3 e integración |
| [firmware/](firmware/) | Control de la ESP32 en MicroPython, lectura de sensores y comunicación. | Parcial 2 e integración |
| [docs/](docs/) | Manual de usuario ilustrado, esquema de conexiones y capturas. | Entrega final |

**Ir a:** [Alcance](#alcance-y-estado-de-la-entrega) · [Instalación](#instalación) · [Demostración](#demostración-guiada) · [Pantallas](#operación) · [Arquitectura](#arquitectura) · [Montaje](#montaje-y-conexiones) · [Mensajes MQTT](#comunicación-mqtt) · [Verificación](#verificación) · [Solución de problemas](#solución-de-problemas) · [Mantenimiento](#mantenimiento-de-la-entrega)

## Alcance y estado de la entrega

ATLAS es un prototipo académico para estudiar una pregunta de control: **¿qué hizo la unidad después de recibir la orden del operador?** La respuesta se observa en los indicadores del montaje, en la telemetría y en la bitácora de la estación.

| Entorno | Qué se puede comprobar | Estado de la evidencia |
|---|---|---|
| Laboratorio local | Conducción, proximidad, rescate y consulta de eventos desde una sola aplicación. | Implementado. Las capturas muestran la interfaz en funcionamiento. |
| Integración MQTT | Intercambio de órdenes y estados, parada por pérdida de órdenes y control de la bomba. | Comprobado en un banco local con entradas y salidas emuladas. |
| Montaje público de Wokwi | Correspondencia entre la maniobra en pantalla, los indicadores de tracción y el relé. | Montaje disponible. La [prueba de aceptación](#prueba-de-aceptación-en-el-montaje-en-línea) permite repetir la secuencia completa. |
| Vehículo físico | Desplazamiento real, distancia de frenado y caudal de la bomba. | Pendiente de montaje, calibración y ensayos físicos. |

## Interfaz gráfica · Parcial 3 e integración

Al abrir la aplicación, el laboratorio local permite practicar sin una placa. Al activar **Usar vehículo Wokwi**, el panel toma los datos de la ESP32 simulada. Durante una maniobra, compare **potencia solicitada** con **potencia aplicada**: una solicitud del 40 % puede dar como resultado 0 % si el vehículo alcanzó su margen de parada.

![Puesto de conducción de ATLAS. Los indicadores muestran movimiento, distancia y potencia. Debajo están el joystick y la lectura de la maniobra.](docs/imagenes/conduccion.png)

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

**Acceso desde el teléfono.** Conecte el computador y el teléfono a la misma red privada. En lugar de la aplicación de escritorio, ejecute el siguiente comando y abra en el navegador del teléfono la dirección que aparece en la consola. Si la dirección impresa no corresponde al adaptador Wi-Fi, consulte su IPv4 con `ipconfig` y abra `http://IP_DEL_COMPUTADOR:8550`. Mantenga la consola abierta mientras usa la interfaz. Use una sola estación de mando para cada prueba.

~~~powershell
.\.venv\Scripts\python.exe interfaz\movil.py
~~~

## Demostración guiada

1. Inicie el [montaje final de Wokwi](https://wokwi.com/projects/482229795251399681). Fije el HC-SR04 a **50 cm** y el NTC a **25 °C**. En **Parámetros → Origen de las lecturas**, active **Usar vehículo Wokwi** y espere **ESP32 en línea**.
2. Desde **Panel**, avance al **40 %** y suelte el joystick. Observe IN1 e IN3 durante el avance. La distancia del panel disminuye y se estabiliza al soltar.
3. Ajuste el ultrasónico a **6 cm**, con el margen de parada en **8 cm**. Intente avanzar: el panel indica la proximidad y la placa mantiene la tracción en cero. Retroceda para recuperar espacio.
4. Vuelva a colocar el obstáculo a **50 cm**. En **Bomberos**, active **Bomba automática** y suba el NTC a **65 °C**. Compruebe el LED de carga y la confirmación en pantalla. Baje el NTC a **25 °C** para apagar el relé.
5. Abra **Eventos**, filtre por **Rescate** y localice los cambios confirmados de la bomba. Desde escritorio puede guardar las coincidencias como CSV. Para concluir, compruebe **Detenido**, potencia **0 %** y bomba apagada antes de detener el simulador.

## Operación

| Vista (escritorio / teléfono) | Acciones principales |
|---|---|
| **Panel / Mando** | Arrastrar el joystick para avanzar, retroceder, girar o describir una diagonal. Soltar para detener. En escritorio, Esc centra el mando. Revisar movimiento, potencia, espacio disponible y gráficas. |
| **Bomberos / Rescate** · [Ver pantalla](docs/imagenes/rescate.png) | Observar la detección y la temperatura. En modo automático, verificar la activación del relé. En modo manual, usar **Encender bomba** o **Apagar bomba** y leer el estado devuelto. |
| **Eventos** · [Ver pantalla](docs/imagenes/eventos.png) | Buscar por mensaje, fecha u hora y filtrar por categoría. Abrir un registro, añadir una nota, seleccionar registros, borrar con confirmación o exportar los resultados desde escritorio. |
| **Parámetros / Ajustes** · [Ver pantalla](docs/imagenes/parametros.png) | Elegir el origen, la potencia solicitada, el límite del 60 %, el margen de parada y los avisos. En el laboratorio local también se pueden modificar la distancia y la disponibilidad del sensor. |

<details>
<summary>Ver las cuatro pantallas de escritorio</summary>

<table>
<tr><td width="50%"><b>Panel</b><br><img src="docs/imagenes/conduccion.png" alt="Joystick, distancia frontal y potencia aplicada"></td><td width="50%"><b>Bomberos</b><br><img src="docs/imagenes/rescate.png" alt="Control de la bomba y evolución térmica"></td></tr>
<tr><td width="50%"><b>Eventos</b><br><img src="docs/imagenes/eventos.png" alt="Buscador, categorías y registros de la unidad"></td><td width="50%"><b>Parámetros</b><br><img src="docs/imagenes/parametros.png" alt="Potencia, límite frontal y origen de las lecturas"></td></tr>
</table>
</details>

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

### Conceptos de Programación II en el código

| Concepto | Implementación | Efecto observable |
|---|---|---|
| Clases e instancias | [Tendencia](interfaz/tendencias.py) guarda muestras, curvas y ventana temporal para cada gráfica. | Congelar la curva de temperatura permite inspeccionarla mientras las demás continúan en directo. |
| Eventos y funciones de respuesta | [El joystick](interfaz/main.py) conecta los gestos de arrastre con `orientar()` y el fin o la cancelación del gesto con `soltar()`. | Al soltar el mando se solicita una parada. |
| Diccionarios y tuplas | [Motores.DIRECCIONES](firmware/motores.py) relaciona cada dirección con cuatro bits, en el orden IN1, IN2, IN3 e IN4. | Al invertir la marcha cambia el par de LED de dirección. |
| Validación de entradas | [valida() y salidas()](firmware/control.py) comprueban el formato del mensaje y, por separado, si la maniobra está permitida. | Una orden de avance válida puede terminar en reposo por proximidad. |
| Persistencia y selección | [Vehiculo.registrar()](interfaz/vehiculo.py) escribe en SQLite. [Eventos](interfaz/eventos.py) conserva los identificadores seleccionados en un conjunto. | Una nota permanece al cerrar la aplicación y puede exportarse o eliminarse individualmente. |
| Temporización | [El enlace de escritorio](interfaz/enlace.py) mide la antigüedad del último estado con reloj monotónico. [El ciclo de placa](firmware/remoto.py) mide la vigencia de la orden. | La interfaz avisa si falta telemetría y la placa puede detenerse aunque el operador haya perdido la conexión. |

## Firmware ESP32 · Parcial 2 e integración

El montaje integrado sustituye los controles de marcha por órdenes MQTT y conserva el pulsador local de parada. El código de tracción y la lectura del eco se complementan con el termistor y el relé. [Abrir el circuito y su firmware en Wokwi](https://wokwi.com/projects/482229795251399681)

## Montaje y conexiones

[![Montaje de ATLAS en Wokwi con la ESP32, el ultrasónico, el termistor, el pulsador, seis indicadores de tracción y el relé de la bomba.](docs/imagenes/montaje-wokwi.png)](docs/imagenes/montaje-wokwi.png)

A la izquierda de la ESP32 está el pulsador **DETENER**. Encima de la placa se encuentran el sensor de distancia **HC-SR04** y el termistor **NTC**. En el centro, los LED verdes **ENA** y **ENB** indican la potencia de cada lado del vehículo. Los cuatro LED azules **IN1–IN4** permiten identificar el sentido de giro. A la derecha, el relé conmuta el LED **BOMBA**, que representa la carga en el simulador. [Abrir el montaje interactivo en Wokwi](https://wokwi.com/projects/482229795251399681)

**Esquema de conexiones por pin**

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

## Comunicación MQTT

MQTT distribuye mensajes por canales llamados *tópicos*. El servidor de demostración es `broker.emqx.io`, puerto TCP `1883`. Ambos extremos comparten la base `emunoz2/atlas/479614304886635521`. Este texto es el identificador del canal configurado en el software. El enlace al montaje final de Wokwi tiene otro número.

### Configuración del enlace

| Parámetro | Dónde se configura | Cuándo cambiarlo |
|---|---|---|
| Servidor y prefijo MQTT | Constantes `BROKER` y `BASE` en [la interfaz](interfaz/enlace.py) y [la ESP32](firmware/remoto.py). | Para usar otro servidor o aislar dos montajes. Ambos extremos deben compartir los valores. |
| Origen de la distancia | `SIMULAR_DESPLAZAMIENTO` en [remoto.py](firmware/remoto.py). | Use `True` para la escena móvil de Wokwi y `False` para publicar directamente la lectura del ultrasónico. |
| Acceso desde el teléfono | [movil.py](interfaz/movil.py) escucha en todas las interfaces de red del computador, puerto 8550. | Inicie este modo solo en la red local prevista para la práctica. Al cerrar el proceso termina el servicio web. |

La versión publicada lee la configuración MQTT de los módulos Python. Crear un archivo `.env` por sí solo no cambia el servidor ni el prefijo.

### Interfaz → ESP32

**Tópico:** `emunoz2/atlas/479614304886635521/orden`. La interfaz solicita una maniobra y repite el identificador de la sesión que anunció la placa. Ejemplo correspondiente a la prueba local del 3 de diciembre de 2026:

~~~json
{"orden":"avanzar derecha","potencia":55,"margen":8,"sesion":"c5cd4d586c366326","automatico":true,"bomba":false,"bloqueo":false}
~~~

### ESP32 → interfaz

**Tópico:** `emunoz2/atlas/479614304886635521/estado`. Estado recibido en el banco local durante esa diagonal:

~~~json
{"sesion":"c5cd4d586c366326","estado":"avanzar derecha","potencia":55,"distancia":46.856750000000005,"temperatura":95.6,"sensor_cm":50.0,"modelo_wokwi":true,"automatico":true,"bomba":true,"detectado":true,"paro":false}
~~~

El ultrasónico permaneció en **50,0 cm** y el panel mostró **46,9 cm** de distancia de escena. En la orden, `bomba: false` corresponde a la petición manual. En la respuesta, `bomba: true` indica que la lógica automática activó el relé al cumplirse los dos umbrales.

| Campo del mensaje | Tipo y unidad | Interpretación |
|---|---|---|
| `orden`, `potencia`, `margen` (orden) | Dirección admitida, entero de 0 a 100 %, entero de 2 a 100 cm. | Maniobra solicitada y distancia mínima para aproximarse. |
| `automatico`, `bomba`, `bloqueo` (orden) | Tres booleanos JSON. | Selección de modo, petición manual de bombeo e inhibición de las salidas. |
| `sesion` (ambos sentidos) | Cadena emitida por la placa. | Asocia cada orden a la conexión vigente de la ESP32. |
| `estado`, `potencia` (estado) | Nombre de maniobra y entero en %. | Movimiento y potencia efectivos tras aplicar las reglas de control. |
| `distancia`, `sensor_cm`, `temperatura` (estado) | Centímetros, centímetros y grados Celsius. Una lectura ausente se representa con `null`. | Distancia utilizada para decidir, eco del sensor y temperatura del NTC, respectivamente. |
| `modelo_wokwi`, `automatico`, `bomba`, `detectado`, `paro` (estado) | Cinco booleanos JSON. | Modelo de distancia activo, modo de bombeo, salida del relé, condición térmica y pulsador local. |

La placa genera una sesión al conectarse. La interfaz toma ese valor del estado y lo devuelve en sus órdenes. La placa comprueba nombre de maniobra, tipos, rangos y sesión antes de actuar. El control renueva órdenes aproximadamente cada 0,1 s y la placa informa aproximadamente cada 0,3 s. Los mensajes se transmiten con QoS 0 y sin retención. La pérdida de una orden aislada puede compensarse con la siguiente actualización.

Si pasan más de **900 ms** sin una orden válida, el firmware lleva motores y relé a reposo. La aplicación considera reciente la telemetría durante **1,5 s**. La sesión descarta órdenes antiguas. El servidor público carece de autenticación de operador y el enlace usa TCP sin cifrado. Esta configuración corresponde a una demostración con una sola unidad.

### Reproducir el montaje en Wokwi

La ruta recomendada es iniciar el proyecto guardado en Wokwi. Para reconstruirlo, cree un proyecto ESP32 con MicroPython y copie los seis archivos Python del montaje y su `diagram.json` al mismo nivel dentro del editor. La placa arranca con `main.py` y se conecta a `Wokwi-GUEST` con contraseña vacía. En la carpeta publicada en GitHub falta el diagrama en `firmware/` y el cliente MQTT figura como `mqtt__simple`. El proyecto final de Wokwi contiene el diagrama y el módulo con su nombre importable, `mqtt_simple.py`.

### Preparación de una ESP32 física

La guía de montaje y las pruebas de esta entrega corresponden al simulador. Para trasladar el control a una ESP32 DevKit V1, el procedimiento previsto es el siguiente:

1. Instale MicroPython para su modelo de ESP32. Copie los seis módulos del montaje final al directorio de arranque de la placa, incluido `mqtt_simple.py`. El archivo `diagram.json` se utiliza en Wokwi.
2. En `remoto.py`, sustituya la red virtual por las credenciales de su red y establezca `SIMULAR_DESPLAZAMIENTO = False` para trabajar con el eco medido. Configure el mismo servidor y prefijo MQTT en la placa y en `interfaz/enlace.py`.
3. Compruebe alimentación, masa común, adaptación del nivel ECHO y polaridad de las salidas. Ensaye primero con LED indicadores. Los motores y la bomba físicos requieren sus propios controladores, alimentación y protecciones.
4. Con el mando en reposo, verifique una distancia conocida y la temperatura ambiente. Compruebe el paro local y la pérdida de órdenes antes de ensayar actuadores.

### Simplificaciones y límites

| Decisión del prototipo | Consecuencia para la interpretación |
|---|---|
| Los LED representan señales de tracción y la carga conmutada del relé. | Permiten observar el sentido y la orden de bombeo. Medir velocidad de rueda o caudal exigiría instrumentación adicional. |
| Wokwi calcula desplazamiento a partir de potencia y tiempo. | La distancia de escena puede cambiar con el ultrasónico fijo. En una placa física se debe usar la lectura directa y comprobarla con distancias conocidas. |
| La detección combina temperatura local y proximidad frontal. | Un objeto caliente cercano cumple la regla del ejercicio. Verificar una llama o la extinción efectiva exige sensores y ensayos específicos. |
| Una estación controla una unidad mediante un servidor público. | Para un despliegue con varias unidades se requieren identidades y permisos por vehículo, autenticación y transporte cifrado. |

## Código fuente

```text
Proyecto/
├── interfaz/
│   ├── main.py, movil.py                 Entradas de escritorio y web
│   ├── enlace.py                        Comunicación con la placa
│   ├── vehiculo.py, incendio.py          Simulación local
│   ├── eventos.py, tendencias.py         Bitácora y gráficas
│   └── paneles.py, estilos.py, assets/   Controles y recursos visuales
├── firmware/
│   ├── main.py, remoto.py                Arranque y ciclo de control
│   ├── control.py                       Reglas de tracción y rescate
│   └── motores.py, sensor.py             Actuadores y medición frontal
└── docs/
    ├── manual-atlas.pdf                  Manual ilustrado
    └── imagenes/                        Esquema y capturas
```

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

### Prueba reproducible de las reglas de control

Desde la raíz del repositorio, ejecute este bloque en PowerShell con Python 3.14. Importa la misma función que usa la placa y comprueba tres decisiones con entradas conocidas. Puede ejecutarse con Wokwi cerrado.

~~~powershell
@'
from firmware.control import salidas, valida

orden = dict(orden="avanzar", potencia=40, margen=8,
             automatico=True, bomba=False, bloqueo=False)
assert valida(orden)
assert salidas(orden, 50, 25, True) == ("avanzar", 40, False, False)
assert salidas(orden, 6, 65, True) == ("detener", 0, True, True)
assert salidas(orden, 6, 65, False) == ("detener", 0, False, True)
print("Tres casos de control correctos")
'@ | py -3.14 -
~~~

El segundo caso ilustra por qué tracción y rescate tienen salidas independientes: a 6 cm se detiene el avance, pero la detección a 65 °C mantiene la bomba automática activa. El tercer caso conserva la detección e inhibe también el relé. Esta prueba cubre la decisión en código. La entrega y recepción de mensajes se comprueban con la prueba de integración descrita arriba.

### Datos, privacidad y recuperación

La tabla SQLite `eventos` guarda dos campos de texto, `fecha` y `mensaje`. La interfaz utiliza el identificador de fila para seleccionar y eliminar registros concretos. En la vista móvil los datos se guardan en el computador que ejecuta la aplicación. Para conservar evidencia de una práctica, exporte la selección antes de vaciar el historial. [Registro](interfaz/vehiculo.py) · [Consulta y exportación](interfaz/eventos.py)

La sesión MQTT permite descartar órdenes de conexiones anteriores. Cualquier usuario con acceso al servidor público y a esos tópicos puede observar los mensajes. Reserve ese servidor para la simulación. Para operar hardware compartido se requieren credenciales por unidad, permisos por tópico y transporte cifrado.

Si falla la conexión del firmware, el ciclo desactiva motores y relé antes del siguiente intento. La interfaz descarta estados retenidos y mensajes con campos inválidos. Tras una interrupción, compruebe que el indicador vuelva a **ESP32 en línea** y que las salidas estén en reposo antes de solicitar otra maniobra. [Ciclo del firmware](firmware/remoto.py) · [Validación en la estación](interfaz/enlace.py)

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

**Material de consulta** · [Montaje inicial del parcial 2](https://wokwi.com/projects/479614304886635521) · [montaje de la entrega integrada](https://wokwi.com/projects/482229795251399681) · [repositorio de referencia para la organización de la documentación](https://github.com/Soros6999/monitor-celo-leche-esp32).


## Mantenimiento de la entrega

- **Revisión utilizada.** Para identificar una entrega al reproducir una prueba, ejecute `git rev-parse --short HEAD` desde la raíz y anote el resultado. El historial de commits permite localizar esa revisión. El repositorio carece de etiquetas de versión y de un flujo de integración continua en esta entrega.
- **Reporte de fallos.** Indique la revisión, el modo utilizado (local o Wokwi), la maniobra, los valores de distancia y temperatura y el resultado esperado y observado. Adjunte el mensaje de la consola si se interrumpió la comunicación. [Incidencias del proyecto](https://github.com/emunoz2-code/Proyecto/issues)
- **Propuestas de cambio.** Puede presentar una rama con el ajuste y documentar el resultado de la prueba afectada. Si cambia el formato MQTT, compruebe ambos extremos y actualice los ejemplos de esta página en la misma propuesta. [Pull requests](https://github.com/emunoz2-code/Proyecto/pulls)
- **Próximas verificaciones.** Quedan por registrar la ejecución completa sobre el servidor público y las mediciones físicas de distancia, frenado y bombeo. Para comparar resultados, conserve la revisión, las condiciones iniciales y los eventos de cada ensayo.
- **Licencia.** Al cierre de esta entrega el repositorio no incluye un archivo de licencia. Los responsables académicos figuran al inicio de esta página.
