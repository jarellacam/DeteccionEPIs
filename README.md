# Sistema de Detección de EPIs mediante Visión Artificial

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-111F68) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)

> Detecta en tiempo real si un operario lleva casco y chaleco, con un filtro de persistencia que evita que la alarma salte por fallos puntuales del modelo.

## Introducción
Este proyecto consiste en el desarrollo de una aplicación funcional para la monitorización de seguridad en entornos laborales. Utilizando el modelo YOLOv8, el sistema es capaz de identificar en tiempo real si los operarios cumplen con las normas de seguridad, específicamente en el uso de cascos y chalecos. La interfaz se ha implementado con Streamlit para facilitar su despliegue y uso sin necesidad de conocimientos técnicos previos por parte del usuario final.

## Funcionamiento del sistema
El software procesa el flujo de vídeo de la webcam y aplica una serie de filtros y lógicas de control para asegurar que las detecciones sean fiables:

* **Inferencia con YOLOv8**: se utiliza un modelo entrenado específicamente para detectar personas, cascos y chalecos.
* **Filtro de persistencia**: para evitar que la alarma salte por fallos puntuales del modelo (detecciones fantasma), se ha programado un buffer que analiza los últimos 10 frames. Solo se confirma la infracción si se detecta falta de EPI en la mayoría de ellos.
* **Captura de evidencias**: el sistema guarda automáticamente una imagen de la infracción en una carpeta local, gestionando este proceso en un hilo secundario para no ralentizar el vídeo.

## Métricas del modelo
El modelo se ha evaluado utilizando las métricas estándar de detección de objetos. Los resultados reflejan un equilibrio sólido entre velocidad de proceso y precisión:

| Métrica | Valor | Comentario |
|---|---|---|
| Precisión general | **0.774** | El modelo es bastante fiable localizando los objetos de interés |
| Detección de personas | **0.87** | La clase más robusta |
| Detección de cascos | Menor | Objeto más pequeño y con menos ejemplos en el dataset |
| Umbral de confianza elegido | **0.28** | Busca minimizar los falsos negativos |

![Resultados del entrenamiento](reports/results.png)

En `reports/` están el resto de gráficas del entrenamiento: matriz de confusión normalizada, curva F1 y distribución de etiquetas.

## Estructura de archivos
```text
DeteccionEPIs/
├── notebook/
│   └── entrenamientoYOLOv8.ipynb   # Entrenamiento y evaluación del modelo
├── reports/                        # Matriz de confusión, curva F1, resultados...
├── src/
│   └── interfaz.py                 # Interfaz Streamlit y lógica de detección
├── models/
│   └── best.pt                     # Pesos del modelo entrenado (ver nota)
└── requerimientos.txt
```

> **Nota:** el archivo `models/best.pt` no se incluye en el repositorio por su tamaño. Se genera al ejecutar el notebook de entrenamiento; cópialo en `models/` antes de lanzar la app.

## Requisitos e instalación
Para ejecutar el proyecto es necesario tener instalado Python 3.12.

```bash
git clone https://github.com/jarellacam/DeteccionEPIs.git
cd DeteccionEPIs
pip install -r requerimientos.txt
streamlit run src/interfaz.py
```

## Conclusiones
Aunque el modelo presenta limitaciones en escenarios con mucho ruido visual o poca iluminación (debido al desbalanceo de clases en el entrenamiento original), la implementación de lógica adicional en el código ha permitido obtener un sistema estable y útil para un entorno de pruebas real.

---

**Autor:** Juan Arellano Cameo · [LinkedIn](https://www.linkedin.com/in/juann-arellano) · [GitHub](https://github.com/jarellacam)
