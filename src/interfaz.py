import streamlit as st
import cv2
import math
import time
import os
import threading
from datetime import datetime
from ultralytics import YOLO

st.set_page_config(
    page_title= "EPI Detector",
    page_icon="👷",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CONFIGURACIÓN INICIAL
RUTA_MODELO = 'models/best.pt'
ID_WEBCAM = 0

# FUNCIONES DE CARGA
@st.cache_resource
def cargar_modelo(ruta):
    '''
    Carga el modelo YOLO en la caché
    
    '''
    try:
        modelo = YOLO(ruta)
        return modelo
    except Exception as e:
        st.error(f"ERROR al cargar el modelo: {e}")
        return None
    

# LÓGICA DE DETECCIÓN
def procesar_frame(frame,modelo, config, filtro_clases):
    '''
    Realiza la inferencia y dibuja las bounding boxes
    Devuelve: frame procesado, conteo de direcciones,alarma 
    '''
    # Inferencia
    # verbose = False evita que se imprima el tiempo
    # de cada etapa
    resultados = modelo(frame, conf = config, verbose = False)

    # Iniciamos contadores
    # Iniciamos contadores actualizados según tus labels
    conts = {"Person": 0, "Helmet": 0, "Vest": 0, "Shoe": 0}
    alarma = False

    for r in resultados:
        lotes = r.boxes
        for lote in lotes:
            x1, y1, x2, y2 = map(int, lote.xyxy[0])
            clase = int(lote.cls[0])
            conf = math.ceil((lote.conf[0] * 100)) / 100
            label = modelo.names[clase] # Aquí label será algo como "industrial-safety-helmet"

            if label not in filtro_clases:
                continue

            # LÓGICA DE CATEGORIZACIÓN
            color = (0, 255, 0) # Verde por defecto
            
            label_lower = label.lower()
            
            if "man" in label_lower or "person" in label_lower:
                conts["Person"] += 1
                color = (255, 0, 0) # Azul para personas

            elif any(x in label_lower for x in ["helmet", "kask", "hard-hat"]):
                conts["Helmet"] += 1
                color = (0, 255, 0) # Verde para cascos
                
            elif "vest" in label_lower:
                conts["Vest"] += 1
                color = (0, 255, 255) # Amarillo para chalecos
                
            elif "shoe" in label_lower:
                conts["Shoe"] += 1
                color = (255, 255, 0) # Cian para botas
            
            else:
                color = (0, 165, 255) # Naranja para otros (gafas, mascarillas)

            # Dibujamos
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, f'{label[:15]} {conf}', (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                

    # LÓGICA DE NEGOCIO 
    # HEURÍSTICA: Si hay menos cascos que personas --> ALERTA
    if conts["Person"] > conts["Helmet"]:
        alarma = True
        cv2.putText(frame, "ALERTA: OPERARIO SIN CASCO", (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
        
    return frame, conts, alarma

# INTERFAZ CON LA QUE INTERACTUA EL USUARIO
def main():
    # Sidebar
    st.sidebar.title("PANEL DE CONTROL")
    st.sidebar.markdown("---")

    # Inicialización de variables de sesión (Memoria de la app)
    if 'buffer_alarmas' not in st.session_state:
        st.session_state.buffer_alarmas = []
    if 'ultima_captura' not in st.session_state:
        st.session_state.ultima_captura = 0
    if 'total_infracciones' not in st.session_state:
        st.session_state.total_infracciones = 0

    # Cargamos el modelo
    modelo = cargar_modelo(RUTA_MODELO)
    if not modelo:
        st.warning(f"No se encontró el modelo en {RUTA_MODELO}. Genera best.pt con el notebook de entrenamiento y cópialo en models/.")
        st.stop()
        
    # Controles
    config = st.sidebar.slider("Umbral de Confianza", 0.0, 1.0, 0.30, 0.05)

    # Sacamos el nombre de las clases del modelo
    nombre_clases = list(modelo.names.values())
    clase_selec = st.sidebar.multiselect("Clases a detectar", nombre_clases, default = nombre_clases[:3])

    st.title("SISTEMA INTELIGENTE DE DETECCIÓN DE EPIs")
    st.markdown("**Estado:** `Sistema Iniciado` | **Cámara:** `Activada`")

    col1, col2 = st.columns([0.7,0.3])

    with col1:
        stframe = st.empty()

    with col2:
        st.subheader("Estadísticas en tiempo real")
        
        st_alerta = st.empty()
        st_contPersonas = st.empty()
        st_contCascos = st.empty()

        botonInicio = st.button("Inicio Detección", type = "primary" )
        botonFin = st.button("Detener")

        # Bucle de Captura de video
        if botonInicio:
            # IMPORTANTE: Aseguramos que la carpeta exista antes de empezar
            if not os.path.exists('capturas_infracciones'):
                os.makedirs('capturas_infracciones')

            captura = cv2.VideoCapture(ID_WEBCAM)

            while captura.isOpened() and not botonFin:
                ret, frame = captura.read()
                if not ret:
                    st.error("No se puede acceder a la cámara")
                    break

                # Procesamiento del frame
                frame_procesado, conts, alarma_instantanea = procesar_frame(frame, modelo, config, clase_selec)

                # Suavizado temporal
                st.session_state.buffer_alarmas.append(alarma_instantanea)
                if len(st.session_state.buffer_alarmas) > 10:
                    st.session_state.buffer_alarmas.pop(0)
                
                alarma_confirmada = sum(st.session_state.buffer_alarmas) > 7

                # Visualización
                frame_rgb = cv2.cvtColor(frame_procesado, cv2.COLOR_BGR2RGB)
                stframe.image(frame_rgb, channels="RGB", use_container_width = True)

                # Métricas
                st_contPersonas.metric("Personas", conts["Person"])
                st_contCascos.metric("Cascos", conts["Helmet"])

                if alarma_confirmada:
                    st_alerta.error("ALERTA!!! Operario sin casco detectado")
                    
                    # Lógica de guardado físico y contador
                    ahora = time.time()
                    if (ahora - st.session_state.ultima_captura) > 5:
                        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                        ruta_foto = f"capturas_infracciones/infraccion_{timestamp}.jpg"
                        
                        # Guardamos la imagen en un hilo secundario para no ralentizar el vídeo
                        threading.Thread(target=cv2.imwrite, args=(ruta_foto, frame_procesado.copy()), daemon=True).start()
                        st.session_state.total_infracciones += 1
                        st.session_state.ultima_captura = ahora
                        # Aviso visual rápido de que se ha guardado
                        st.toast(f"Captura guardada #{st.session_state.total_infracciones}")
                else:
                    st_alerta.success("ZONA SEGURA")

            captura.release()
            
            # RESUMEN DE SESIÓN (Se muestra al darle a "Detener")
            st.markdown("---")
            st.subheader("📊 Resumen de la Sesión")
            c1, c2 = st.columns(2)
            c1.metric("Total Infracciones Capturadas", st.session_state.total_infracciones)
            c2.write("Las imágenes se encuentran en la carpeta: `capturas_infracciones/` dentro de su proyecto.")

if __name__ == "__main__":
    main()
