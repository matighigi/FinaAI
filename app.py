import streamlit as st
import os

# Intentamos importar Groq de forma segura
try:
    from groq import Groq
except ImportError:
    Groq = None

# Configuración de la página
st.set_page_config(
    page_title="FinaAI - Asistente Financiero",
    page_icon="💰",
    layout="wide"  # Cambiamos a wide para aprovechar mejor las pantallas grandes
)

# --- CONFIGURACIÓN DE LA IA CON GROQ ---
API_KEY_GROQ = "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"

if Groq:
    client = Groq(api_key=API_KEY_GROQ)
else:
    client = None

# --- BARRA LATERAL (INPUTS REORGANIZADOS) ---
with st.sidebar:
    st.image("https://img.icons8.com/fluent/96/000000/money-bag.png", width=80)
    st.title("Configuración")
    st.markdown("Introduce tus datos mensuales para que la IA realice el análisis.")
    st.markdown("---")
    
    ingresos = st.number_input(
        "Tus Ingresos Mensuales ($):", 
        min_value=0, 
        value=None, 
        step=50,
        placeholder="Ej: 1500",
        help="Suma tu sueldo y cualquier otra entrada de dinero fija."
    )

    gastos = st.number_input(
        "Tus Gastos Mensuales ($):", 
        min_value=0, 
        value=None, 
        step=50,
        placeholder="Ej: 900",
        help="Suma alquiler, servicios, comida y gastos variables."
    )

    objetivo = st.text_input(
        "¿Cuál es tu objetivo financiero?:",
        value="",
        placeholder="Ej: Armar fondo de emergencia",
        help="Contale brevemente a la IA qué querés lograr."
    )
    
    st.markdown("---")
    # Ponemos el botón destacado en la barra lateral
    botón_generar = st.button("🚀 Generar Diagnóstico", use_container_width=True)

# --- PANEL CENTRAL PRINCIPAL ---
st.title("💰 FinaAI")
st.subheader("Tu Asistente de Planificación Financiera Inteligente")

st.markdown(
    "Bienvenido a **FinaAI**. Una plataforma diseñada para ayudarte a tomar el control de tu dinero. "
    "Completa el formulario de la izquierda y nuestra Inteligencia Artificial basada en **Llama 3.1** "
    "te proporcionará una auditoría presupuestaria y un plan de acción a medida de forma inmediata."
)

st.markdown("---")

# Tarjetas estáticas de bienvenida o ayuda visual si el usuario todavía no tocó el botón
if not botón_generar:
    st.info("👈 Ingresa tus datos en la barra lateral izquierda y presiona el botón para comenzar.")
    
    col_info1, col_info2, col_info3 = st.columns(3)
    with col_info1:
        st.markdown("### 📊 1. Auditoría Real")
        st.caption("Analizamos la salud real de tus finanzas sin rodeos técnicos.")
    with col_info2:
        st.markdown("### ⚖️ 2. Regla 50/30/20")
        st.caption("Evaluamos si la distribución de tus gastos es óptima o peligrosa.")
    with col_info3:
        st.markdown("### 🎯 3. Plan de Acción")
        st.caption("Pasos concretos y numerados para alcanzar tu meta de ahorro.")

# --- PROCESAMIENTO AL TOCAR EL BOTÓN ---
if botón_generar:
    if ingresos is None or gastos is None or objetivo == "":
        st.error("⚠️ Por favor, completa todos los campos en la barra lateral antes de continuar.")
    else:
        # Calcular métricas rápidas locales antes de llamar a la IA
        saldo_restante = ingresos - gastos
        porcentaje_ahorro = round((saldo_restante / ingresos) * 100) if ingresos > 0 else 0
        
        # Mostramos KPIs visuales instantáneos arriba del informe
        st.markdown("### 📈 Indicadores Financieros Rápidos")
        col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
        with col_kpi1:
            st.metric("Ingresos Totales", f"${ingresos:,} USD")
        with col_kpi2:
            st.metric("Gastos Registrados", f"${gastos:,} USD", delta=f"-${gastos:,}", delta_color="inverse")
        with col_kpi3:
            # Si ahorra positivo muestra verde, si da negativo muestra rojo automáticamente
            st.metric(
                "Capacidad de Ahorro", 
                f"${saldo_restante:,} USD", 
                delta=f"{porcentaje_ahorro}% disponible",
                delta_color="normal" if saldo_restante >= 0 else "inverse"
            )
        
        st.markdown("---")
        
        if gastos > ingresos:
            st.warning("⚠️ Alerta Crítica: Tus gastos actuales superan tus ingresos. Es urgente reestructurar el presupuesto.")
            
        if client is None:
            st.error("Error: La librería 'groq' no está instalada o no se pudo inicializar.")
        else:
            with st.spinner("Conectando en vivo con los servidores de Groq (Llama 3.1)..."):
                
                prompt_sistema = (
                    "Eres un asesor financiero experto enfocado en finanzas personales. "
                    "Tu tarea es analizar los ingresos, gastos y objetivos del usuario. "
                    "Debes responder en ESPAÑOL de forma obligatoria estructurando tu salida estrictamente con el siguiente formato Markdown:\n"
                    "## 📊 Diagnóstico Actual\n(Análisis de la salud financiera del usuario)\n"
                    "## ⚖️ Análisis Presupuestario (Regla 50/30/20)\n(Evalúa la distribución de sus gastos)\n"
                    "## 🎯 Plan de Acción para lograr el Objetivo\n(Pasos numerados concretos para alcanzar su meta)\n"
                    "Sé realista, motivador y directo."
                )
                
                mensaje_usuario = f"Ingresos mensuales: ${ingresos} USD. Gastos mensuales: ${gastos} USD. Mi objetivo: {objetivo}"
                
                try:
                    chat_completion = client.chat.completions.create(
                        messages=[
                            {"role": "system", "content": prompt_sistema},
                            {"role": "user", "content": mensaje_usuario}
                        ],
                        model="llama-3.1-8b-instant",
                        temperature=0.3,
                    )
                    
                    st.success("¡Diagnóstico estratégico generado con éxito!")
                    
                    # Diseñamos un contenedor con borde para enmarcar la respuesta de la IA tipo Chat
                    with st.container(border=True):
                        with st.chat_message("assistant", avatar="💰"):
                            st.markdown(chat_completion.choices[0].message.content)
                    
                except Exception as e:
                    st.error(f"Error en la llamada de generación con Groq: {e}")

st.markdown("<br><br>", unsafe_allow_html=True)

# SECCIÓN EXPANDIBLE (Rúbrica obligatoria)
with st.expander("ℹ️ ¿Cómo funciona FinaAI? (Información del Sistema)"):
    st.markdown(
        """
        FinaAI procesa tus datos financieros de forma segura mediante los siguientes pasos:
        1. **Recolección:** Toma tus ingresos, gastos y metas desde el formulario lateral.
        2. **Procesamiento:** La API de **Groq (Modelo Llama 3.1)** evalúa tu capacidad de ahorro aplicando ingeniería de prompts avanzada.
        3. **Salida Dirigida:** El modelo te devuelve un plan de acción directo con un formato estandarizado en Markdown.
        """
    )

# FOOTER
st.markdown(
    "<hr><p style='text-align: center; color: gray; font-size: 0.8rem;'>"
    "FinaAI v2.0 - Desarrollado para el Proyecto Final de Prompt Engineering - Coderhouse</p>", 
    unsafe_allow_html=True
)