import os

import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()


class IAService:
    def __init__(self):
        self.api_key = self._obtener_api_key()
        self.cliente = genai.Client(api_key=self.api_key) if self.api_key else None

    @staticmethod
    def _obtener_api_key():
        # 1. Streamlit Cloud: la clave se guarda en Secrets
        try:
            return st.secrets["GEMINI_API_KEY"]
        except Exception:
            pass
        # 2. Local: la clave viene del archivo .env
        return os.getenv("GEMINI_API_KEY")

    def sugerir_respuesta(self, mensaje_usuario, area_ticket):
        if self.cliente is None:
            return "Error de configuración: no se encontró la GEMINI_API_KEY."

        try:
            prompt = (
                f"Eres un agente de soporte de nivel 1. "
                f"El usuario tiene un problema en el área de {area_ticket}. "
                f"Su mensaje es: '{mensaje_usuario}'. "
                f"Responde de forma amable y técnica en menos de 50 palabras."
            )

            respuesta = self.cliente.models.generate_content(
                model="gemini-3.5-flash-lite",,
                contents=prompt,
            )
            return respuesta.text

        except Exception as e:
            print(f"[IAService] Error: {e}")
            # Temporal, para depurar. Cuando todo funcione, quita el detalle.
            return f"Lo siento, tuve un problema al contactar con la IA. Detalle: {e}"