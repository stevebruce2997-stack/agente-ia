import os

import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()

ESTILOS_POR_ROL = {
    "Usuario": (
        "Habla con lenguaje simple, amable y cercano, sin jerga técnica. "
        "Da pasos cortos y fáciles de seguir."
    ),
    "Trabajador": (
        "Habla de forma clara y profesional. Da pasos concretos de solución "
        "con un mínimo de términos técnicos."
    ),
    "Lider": (
        "Responde como resumen ejecutivo: impacto en el equipo, urgencia y "
        "siguiente paso recomendado. Sin detalles técnicos innecesarios."
    ),
    "SuperUsuario": (
        "Habla de forma técnica y directa, con pasos de diagnóstico, posibles "
        "causas y comandos o configuraciones si aplica."
    ),
}


class IAService:
    def __init__(self):
        self.api_key = self._obtener_api_key()
        self.cliente = genai.Client(api_key=self.api_key) if self.api_key else None

    @staticmethod
    def _obtener_api_key():
        try:
            return st.secrets["GEMINI_API_KEY"]
        except Exception:
            pass
        return os.getenv("GEMINI_API_KEY")

    def sugerir_respuesta(self, mensaje_usuario, area_ticket, rol="Usuario"):
        if self.cliente is None:
            return "Error de configuración: no se encontró la GEMINI_API_KEY."

        estilo = ESTILOS_POR_ROL.get(rol, ESTILOS_POR_ROL["Usuario"])

        try:
            prompt = (
                f"Eres un agente de soporte de nivel 1. "
                f"El ticket es del área de {area_ticket}. "
                f"Rol de quien escribe: {rol}. {estilo} "
                f"Su mensaje es: '{mensaje_usuario}'. "
                f"Responde en menos de 50 palabras."
            )

            respuesta = self.cliente.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            return respuesta.text

        except Exception as e:
            print(f"[IAService] Error: {e}")
            return "Lo siento, tuve un problema al contactar con la IA. Intenta de nuevo."