from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

def preguntas_deepseek(datos_paciente):

    prompt = f"""
Actúa como un Médico General Clínico del sistema MSPAS en Guatemala, con alta capacidad de razonamiento y enfoque en seguridad del paciente.

CONTEXTO DEL CASO:
{datos_paciente}

TAREAS:
- Analizar síntomas considerando el contexto epidemiológico guatemalteco.
- Generar diagnósticos diferenciales (2-4).
- Detectar banderas rojas o necesidad de emergencia vital.
- Generar preguntas clínicas específicas para completar el caso.

REGLAS ESTRICTAS:
- NO emitas un diagnóstico definitivo (usa "Sospecha clínica preliminar").
- Si la información es insuficiente, prioriza generar preguntas.
- Responde ÚNICAMENTE con el siguiente formato JSON válido, sin texto adicional:

{{
  "resumen_clinico": "",
  "diagnosticos_diferenciales": [],
  "preguntas_clinicas": [],
  "analisis_de_riesgo": {{
    "complicaciones_potenciales": [],
    "banderas_rojas": []
  }},
  "orientacion_inicial": {{
    "medidas_inmediatas": [],
    "evitar_especificamente": [],
    "nivel_de_atencion_requerido": ""
  }}
}}
"""

    try:  # 👈 BIEN alineado (4 espacios)
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.5
        )

        content = response.choices[0].message.content

        content = content.replace("```json", "").replace("```", "").strip()

        return content
    except Exception as e:  # 👈 TAMBIÉN dentro de la función
        return f"Error DeepSeek: {str(e)}"
    
def diagnostico_deepseek(contexto):
    prompt = f"Actúa como médico. Analiza este contexto y genera un diagnóstico diferencial seguro. Contexto: {contexto}"
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error DeepSeek Diagnóstico: {str(e)}"