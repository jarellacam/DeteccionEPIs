## Sistema de Detección de EPIs mediante Visión Artificial ##

# Introduccion #
Este proyecto consiste en el desarrollo de una aplicación funcional para la monitorización de seguridad en entornos laborales. Utilizando el modelo YOLOv8, el sistema es capaz de identificar en tiempo real si los operarios cumplen con las normas de seguridad, específicamente en el uso de cascos y chalecos. La interfaz se ha implementado con Streamlit para facilitar su despliegue y uso sin necesidad de conocimientos técnicos previos por parte del usuario final.

# Funcionamiento del Sistema
El software procesa el flujo de video de la webcam y aplica una serie de filtros y lógicas de control para asegurar que las detecciones sean fiables:

* __Inferencia con YOLOv8__: Se utiliza un modelo entrenado específicamente para detectar personas, cascos y chalecos.

* __Filtro de Persistencia__: Para evitar que la alarma salte por fallos puntuales del modelo (detecciones fantasma), se ha programado un buffer que analiza los últimos 10 frames. Solo se confirma la infracción si se detecta falta de EPI en la mayoría de ellos.

* __Captura de Evidencias__: El sistema guarda automáticamente una imagen de la infracción en una carpeta local, gestionando este proceso en un hilo secundario para no ralentizar el video.

# Metricas del Modelo
El modelo se ha evaluado utilizando las métricas estándar de detección de objetos. Los resultados reflejan un equilibrio sólido entre velocidad de proceso y precisión:

* __Precision General__: __0.774__. Esto indica que el modelo es bastante fiable en la localización de los objetos de interés.

* __Rendimiento por Clase__: La detección de personas es muy robusta __(0.87)__, mientras que la de cascos es algo más sensible debido a que el objeto es más pequeño y había menos ejemplos en el dataset.

* __Punto de Operación__: Se ha determinado que el umbral de confianza ideal para el despliegue es __0.28__, buscando minimizar los falsos negativos.

# Estructura de Archivos
* __src/:__ Contiene el script de la interfaz y la lógica de procesamiento.

* __models/:__ Archivo best.pt con los pesos del modelo entrenado.

* __reports/:__ Gráficas resultantes del entrenamiento (Matriz de confusión, curvas PR, etc.).

* __requirements.txt:__ Listado de librerías necesarias para ejecutar el proyecto.

# Requisitos e Instalacion
Para ejecutar el proyecto es necesario tener instalado Python 3.12. Los pasos para la puesta en marcha son:

* Clonar el repositorio.

* Instalar dependencias:
```
 pip install -r requirements.txt.
```


* Ejecutar la aplicación:

```
 streamlit run src/app.py.
```

# Conclusiones
Aunque el modelo presenta limitaciones en escenarios con mucho ruido visual o poca iluminación (debido al desbalanceo de clases en el entrenamiento original), la implementación de lógica adicional en el código ha permitido obtener un sistema estable y útil para un entorno de pruebas real.