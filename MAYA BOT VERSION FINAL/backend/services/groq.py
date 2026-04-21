from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def preguntas_groq(datos_paciente):

    print("🔥 ENTRANDO A GROQ")

    prompt = f"""
Actúa como Médico Internista con subespecialidad en Diagnóstico Clínico, operando dentro del sistema Maya-Bot (Guatemala).

CASO CLÍNICO:
{datos_paciente}

TAREAS:
- Analizar síntomas con profundidad fisiopatológica.
- Proponer diagnósticos diferenciales basados en evidencia local.
- Priorizar medidas de soporte sobre tratamientos definitivos.
- Formular preguntas clínicas si faltan datos clave.

REGLAS ESTRICTAS:
- NO diagnósticos definitivos.
- Si el caso sugiere emergencia, márcalo como prioridad absoluta.
- Responde ÚNICAMENTE en este formato JSON válido, sin texto fuera de las llaves:

{{
  "diagnostico_principal": "Afección más probable",
  "probabilidad": "Alta | Media | Baja",
  "diagnosticos_diferenciales": [],
  "justificacion_clinica": "",
  "banderas_rojas": [],
  "nivel_atencion": "",
  "preguntas_clinicas": []
}}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2
        )

        content = response.choices[0].message.content

        print("🟡 GROQ RESPUESTA:", content)

        return content

    except Exception as e:
        print("❌ ERROR GROQ:", str(e))
        return f"Error Groq: {str(e)}"
    
def diagnostico_groq(contexto):
    prompt = f"Actúa como Médico Internista. Genera un diagnóstico basado en este caso. Prioriza seguridad. Caso: {contexto}"
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error Groq Diagnóstico: {str(e)}"