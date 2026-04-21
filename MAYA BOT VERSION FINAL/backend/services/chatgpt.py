from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def analizar_con_chatgpt(datos_paciente, imagen=None, historial="", r_deepseek="", r_groq=""):
    
    # 1. Definir el prompt según la fase
    if r_deepseek == "":
        # FASE 1: Análisis Inicial
        prompt = f"Analiza este caso inicial. Historial: {historial}. Motivo: {datos_paciente} Mira la imagen adjunta si existe para identificar lesiones o signos visuales."
    else:
        # FASE 2: Juez Final
        prompt = f"""
Eres el Director Médico de Maya-Bot. Tu deber es hablarle DIRECTAMENTE AL PACIENTE de forma empática, profesional y conversacional. 
Analiza los reportes de tus asistentes y LA IMAGEN ADJUNTA del paciente.

Aquí tienes los reportes técnicos de tus asistentes médicos en formato JSON:
- Análisis 1: {r_deepseek}
- Análisis 2: {r_groq}
- Lo que dijo el paciente: {datos_paciente}

TU TAREA EXCLUSIVA Y REGLA DE ORO:
1. LO VISUAL MANDA: Si ves que la imagen es un objeto (ej. manzana, reloj) o contradice drásticamente lo que dicen los reportes técnicos, DESCARTA los reportes y explícale al paciente que la imagen no coincide con un caso médico o con sus síntomas.
2. Si la imagen es congruente, traduce los reportes a un mensaje humano y compáralos con lo que ves.

ESTRUCTURA DE TU RESPUESTA:
1. Saludo empático y breve resumen. SI HAY UNA IMAGEN ADJUNTA, MENCIONA OBLIGATORIAMENTE qué observas en ella (ej: color, forma, o si es un objeto).
2. Impresión Clínica: Cuál es la sospecha principal explicada de forma sencilla.
3. Señales de Alarma: Qué síntomas requerirían ir a urgencias inmediatamente.
4. Recomendación y Farmacología: Sugiere pasos a seguir (reposo, exámenes) y sugiere el principio activo para aliviar el dolor si aplica.
5. Incluye obligatoriamente al final: "AVISO LEGAL: Esta información es únicamente informativa. Las sugerencias de principios activos deben ser indicadas en una receta médica formal. Puede adquirirlos en farmacias locales."

REGLAS CRÍTICAS (DESTRUIRÁN EL SISTEMA SI LAS INCUMPLES):
- PROHIBIDO devolver código, llaves {{}}, corchetes [] o formato JSON.
- PROHIBIDO usar formato Markdown (ni asteriscos, ni negritas, ni numerales).
- NO MENCIONES que eres una IA leyendo reportes.
- Redacta en párrafos limpios, separados por un salto de línea.
"""
    
    # 2. Construir la estructura principal del mensaje
    contenido = [{"type": "text", "text": prompt}]
    
    # 3. Validación segura para la imagen
    if imagen:
        # Extraemos el string por si el frontend mandó el diccionario por error
        if isinstance(imagen, dict) and "inlineData" in imagen:
            b64_data = imagen["inlineData"].get("data", "")
            mime = imagen["inlineData"].get("mimeType", "image/jpeg")
            imagen = f"data:{mime};base64,{b64_data}"
            
        # Si es un texto válido, lo preparamos para OpenAI
        if isinstance(imagen, str) and imagen.strip() != "":
            # Verificamos si ya trae la cabecera data:image
            if not imagen.startswith("data:image"):
                url_imagen = f"data:image/jpeg;base64,{imagen}"
            else:
                url_imagen = imagen

            contenido.append({
                "type": "image_url",
                "image_url": {"url": url_imagen}
            })

    # 4. Hacer la llamada a OpenAI
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Eres un médico clínico experto."},
                {"role": "user", "content": contenido}
            ],
            temperature=0.4
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error en ChatGPT: {e}"