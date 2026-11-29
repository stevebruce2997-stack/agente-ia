import streamlit as st

# --- IMPORTACIONES DE TU BACKEND ---
from service.clasificador_service import AgenteClasificador
from service.estimador_service import EstimadorService
from service.evaluacion_service import EvaluacionService
from service.ia_service import IAService
from service.ticket_service import TicketService

# 1. INICIALIZAR EL CEREBRO (Con caché para no reiniciar la IA en cada clic)
@st.cache_resource
def cargar_servicios():
    ia = IAService()
    agente = AgenteClasificador(ia)
    ticket = TicketService(agente=agente)
    estimador = EstimadorService(ticket)
    evaluacion = EvaluacionService(ticket, ia)
    return ia, agente, ticket, estimador, evaluacion

ia_service, agente, ticket_service, estimador, evaluacion = cargar_servicios()

# 2. CONFIGURACIÓN DE MEMORIA (Memoria a corto plazo para la sesión)
if "ticket_creado" not in st.session_state:
    st.session_state.ticket_creado = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# 3. CONFIGURACIÓN VISUAL
st.set_page_config(page_title="Soporte Inteligente AI", page_icon="🤖", layout="wide")

# --- ZONA A: BARRA LATERAL ---
st.sidebar.title("⚙️ Panel de Control")
rol_seleccionado = st.sidebar.selectbox("Selecciona tu rol:", ["Usuario", "Trabajador", "Lider", "SuperUsuario"])
st.sidebar.markdown("---")
# Botón para reiniciar la sesión (como si entrara un nuevo usuario)
if st.sidebar.button("🔄 Nuevo Ticket / Reiniciar"):
    st.session_state.ticket_creado = False
    st.session_state.chat_history = []
    st.rerun()

# --- ZONA B: LIENZO CENTRAL ---
st.title("🤖 Centro de Soporte Inteligente")
st.markdown("Bienvenido al sistema de asistencia potenciado por IA generativa.")
st.markdown("---")

# FASE 1: CREACIÓN DEL TICKET
if not st.session_state.ticket_creado:
    st.subheader("📝 Nuevo Requerimiento")
    nombre_usuario = st.text_input("Ingresa tu nombre:")
    descripcion = st.text_area("Describe tu problema técnico detalladamente:", height=120)

    if st.button("Generar Ticket Inteligente", type="primary"):
        if descripcion.strip() == "" or nombre_usuario.strip() == "":
            st.warning("⚠️ Por favor, ingresa tu nombre y describe el problema.")
        else:
            with st.spinner("🧠 Analizando semánticamente con Gemini..."):
                # 1. La IA hace su trabajo normal y genera el ticket
                ticket_generado = ticket_service.crear_ticket(nombre_usuario, descripcion)
                
                # 2. REGLA VIP PARA EL SUPERUSUARIO
                if rol_seleccionado == "SuperUsuario":
                    ticket_generado.prioridad = "Alta"
                    sla_estimado = 0.1  # Atención casi inmediata
                else:
                    # Lógica normal para el resto de los usuarios
                    sla_estimado = estimador.estimar_horas(ticket_generado.area, ticket_generado.prioridad)
                
                # 3. Guardamos los resultados en la memoria temporal
                st.session_state.ticket_data = {
                    "id": ticket_generado.id_ticket,
                    "area": ticket_generado.area,
                    "prioridad": ticket_generado.prioridad,
                    "sla": sla_estimado
                }
                
                # Preparamos el saludo inicial del Agente en el chat
                saludo_ia = f"Hola {nombre_usuario}, soy tu agente de soporte nivel 1. He registrado tu problema sobre '{descripcion}'. ¿En qué más puedo ayudarte mientras un especialista toma el caso?"
                st.session_state.chat_history.append({"rol": "ia", "texto": saludo_ia})
                
                # Cambiamos de fase
                st.session_state.ticket_creado = True
                st.rerun()

# FASE 2 Y 3: MOMENTO WOW Y CHAT EN VIVO
else:
    # Mostramos las tarjetas reales
    st.success(f"✅ Ticket #{st.session_state.ticket_data['id']} creado y derivado con éxito.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Área Asignada", value=st.session_state.ticket_data["area"])
    with col2:
        st.metric(label="Prioridad", value=st.session_state.ticket_data["prioridad"], 
                  delta=f"SLA garantizado: {st.session_state.ticket_data['sla']} hora(s)", delta_color="inverse")
    
    st.markdown("---")
    st.subheader("💬 Soporte Interactivo en Vivo")
    
    # Dibujamos el historial del chat
    for mensaje in st.session_state.chat_history:
        if mensaje["rol"] == "usuario":
            st.chat_message("user").write(mensaje["texto"])
        else:
            st.chat_message("assistant").write(mensaje["texto"])
            
    # La caja de texto para chatear
    nuevo_mensaje = st.chat_input("Responde al agente de IA aquí...")
    if nuevo_mensaje:
        # Guardamos lo que escribió el usuario
        st.session_state.chat_history.append({"rol": "usuario", "texto": nuevo_mensaje})
        st.chat_message("user").write(nuevo_mensaje)
        
        # Llamamos a tu IA REAL para que responda
        with st.chat_message("assistant"):
            with st.spinner("Escribiendo..."):
                # Construimos el prompt con el rol seleccionado en la barra lateral
                respuesta_ia = ia_service.sugerir_respuesta(nuevo_mensaje, st.session_state.ticket_data["area"], rol_seleccionado)
                st.write(respuesta_ia)
                
                # Guardamos la respuesta en la memoria
                st.session_state.chat_history.append({"rol": "ia", "texto": respuesta_ia})