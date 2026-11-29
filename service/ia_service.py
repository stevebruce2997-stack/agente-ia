import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

class IAService:
    def __init__(self):
        self.cliente = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    def sugerir_respuesta(self, mensaje_usuario, area_ticket):
        try:
            prompt = f"Eres un agente de soporte de nivel 1. El usuario tiene un problema en el área de {area_ticket}. Su mensaje es: '{mensaje_usuario}'. Responde de forma amable y técnica en menos de 50 palabras."
            
            respuesta = self.cliente.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            return respuesta.text
        except Exception as e:
            return "Lo siento, tuve un problema de conexión con el cerebro principal. Por favor, intenta de nuevo."