import os

import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()


def _obtener_api_key():
    # 1. Streamlit Cloud: Secrets
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    # 2. Local: archivo .env
    return os.getenv("GEMINI_API_KEY")


class AgenteClasificador:
    """Agente de IA generativa que razona el contexto para clasificar tickets."""

    def __init__(self, ia_service=None, usar_ia=True):
        api_key = _obtener_api_key()
        self.cliente = genai.Client(api_key=api_key) if api_key else None

    def clasificar(self, descripcion):
        """Devuelve (area, prioridad, metodo)."""
        libreto = (
            "Eres un experto en soporte técnico clasificando tickets. "
            "Lee el problema del usuario y devuelve SOLO DOS PALABRAS separadas por una coma. "
            "Primera palabra (el área): Hardware, Software o Redes. "
            "Segunda palabra (la prioridad): Baja, Media, Alta o Critica. "
            "REGLAS DE RAZONAMIENTO: "
            "- Si el usuario describe daños físicos, humo, llamas, fuego, chispas, "
            "líquidos derramados o riesgo a la integridad física -> Critica. "
            "- Si el problema le impide trabajar por completo (pantalla azul, apagón) -> Alta. "
            "- Si es un problema molesto pero puede seguir trabajando (lentitud, error de programa) -> Media. "
            "- Si es una consulta, instalación o duda general -> Baja. "
            "Ejemplo de tu respuesta exacta: Hardware, Critica"
        )

        if self.cliente is None:
            print("[Clasificador] No se encontró GEMINI_API_KEY.")
            return "Soporte General", "Media", "Reglas-Emergencia"

        try:
            respuesta = self.cliente.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=descripcion,
                config={"system_instruction": libreto},
            )

            resultado = respuesta.text.strip().split(",")
            area = resultado[0].strip()
            prioridad = resultado[1].strip().rstrip(".")

            return area, prioridad, "IA-Gemini"

        except Exception as e:
            print(f"[Clasificador] Error: {e}")
            return "Soporte General", "Media", "Reglas-Emergencia"