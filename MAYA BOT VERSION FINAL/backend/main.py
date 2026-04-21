from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from typing import Any, Optional
import sqlite3
import json
import base64
import io
import openai
import bcrypt
from pydantic import BaseModel

# 🤖 Importaciones de las IAs
from services.chatgpt import analizar_con_chatgpt
from services.deepseek import diagnostico_deepseek, preguntas_deepseek
from services.groq import diagnostico_groq, preguntas_groq

app = FastAPI(title="Maya-Bot: El Cerebro Orquestador")

# ✅ CORS para conexión con el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class RegistroUsuario(BaseModel):
    dpi: str
    nombres: str
    apellidos: str
    password: str
    foto_dpi: str 
    foto_dpi_posterior: str = ""
    historial_medico: Optional[str] = ""

# ---------- Utilidades ----------

def json_utf8(obj: Any, status_code: int = 200) -> Response:
    """Asegura que los JSON se devuelvan en UTF-8 correcto."""
    payload = json.dumps(obj, ensure_ascii=False)
    return Response(content=payload, media_type="application/json", status_code=status_code)

TRADUCCION_HISTORIAL = {
    "cab1": "Dolores de cabeza sin motivo",
    "cab2": "Dolores de cabeza frecuentes",
    "cab3": "Dolor de cabeza por tension o estres",
    "ojo1": "Uso de lentes o anteojos",
    "ojo2": "Cansancio visual",
    "ojo3": "Vista borrosa",
    "ong1": "Dificultad auditiva",
    "ong2": "Infecciones de garganta",
    "ong3": "Acumulacion de cerumen",
    "ong4": "Secrecion nasal frecuente",
    "ale1": "Alergia al polvo",
    "ale2": "Alergia a mariscos",
    "ale3": "Alergia al frio",
    "ale4": "Alergia al cerdo",
    "ale5": "Alergia a penicilina o aspirina",
    "ale6": "Alergia al sol",
    "gas1": "Estomago embotado",
    "gas2": "Agruras",
    "gas3": "Diarrea prolongada",
    "gas4": "Estrenimiento",
    "gas5": "Agruras que suben a la boca (reflujo)",
    "mus1": "Dolor de espalda baja",
    "mus2": "Dolor de cuello",
    "mus3": "Dolor en articulaciones",
    "hab1": "Consumo de tabaco o vape",
    "hab2": "Consumo de alcohol",
    "hab3": "Consumo de drogas",
    "hab4": "Vida sexual activa",
    "hab5": "Uso de metodo anticonceptivo",
    "hab6": "Actividad fisica",
    "hab7": "Duerme 8 horas",
    "hab8": "Se despierta descansado",
    "nut1": "Frecuencia de comidas al dia",
    "nut2": "Se salta comidas principales",
    "nut3": "Consume alimentos naturales",
    "nut4": "Hidratacion principal",
    "nut5": "Buena digestion",
    "nut6": "Energia y peso estable",
    "genh2": "Dolor al orinar (hombre)",
    "genh3": "Calculos en rinones (hombre)",
    "genh4": "Problemas en testiculos",
    "genh5": "Orina 8 o mas veces al dia (hombre)",
    "genm1": "Calculos en rinones (mujer)",
    "genm2": "Ciclos menstruales regulares",
    "genm3": "Flujo vaginal anormal",
    "genm4": "Dolores menstruales intensos",
    "genm5": "Orina 8 o mas veces al dia (mujer)",
    "ap1": "Sobrepeso u obesidad",
    "ap2": "Hospitalizacion previa",
    "ap3": "Cirugia importante previa",
    "ap4": "Dificultad auditiva diagnosticada",
    "ap5": "Problemas de vision diagnosticados",
    "ap6": "Asma u enfermedad respiratoria",
    "ap7": "Rinitis u alergias respiratorias",
    "ap8": "Problemas digestivos cronicos",
    "ap9": "Infeccion de transmision sexual",
    "ap10": "Convulsiones o epilepsia",
    "ap11": "Migranas frecuentes",
    "ap12": "Discapacidad fisica o sensorial",
    "ap13": "Problemas dermatologicos",
    "ap14": "Afectado por COVID-19",
    "ap15": "Vertigo o mareo",
    "ap16": "Embarazo o lactancia",
    "hig1": "Higiene de manos",
    "sexo": "Sexo",
    "sangre": "Tipo de sangre",
    "fecha_nacimiento": "Fecha de nacimiento",
    "telefono": "Telefono de contacto",
    "ap17": "Medicado actualmente",
    "f1_m": "Presion Alta - Madre",
    "f1_p": "Presion Alta - Padre",
    "f1_a": "Presion Alta - Abuelos",
    "f1_h": "Presion Alta - Hermanos",
    "f1_n": "Presion Alta - Ninguno",
    "f2_m": "Diabetes - Madre",
    "f2_p": "Diabetes - Padre",
    "f2_a": "Diabetes - Abuelos",
    "f2_h": "Diabetes - Hermanos",
    "f2_n": "Diabetes - Ninguno",
    "f3_m": "Derrame Cerebral - Madre",
    "f3_p": "Derrame Cerebral - Padre",
    "f3_a": "Derrame Cerebral - Abuelos",
    "f3_h": "Derrame Cerebral - Hermanos",
    "f3_n": "Derrame Cerebral - Ninguno",
    "f4_m": "Infarto Cardiaco - Madre",
    "f4_p": "Infarto Cardiaco - Padre",
    "f4_a": "Infarto Cardiaco - Abuelos",
    "f4_h": "Infarto Cardiaco - Hermanos",
    "f4_n": "Infarto Cardiaco - Ninguno",
    "f5_m": "Cancer - Madre",
    "f5_p": "Cancer - Padre",
    "f5_a": "Cancer - Abuelos",
    "f5_h": "Cancer - Hermanos",
    "f5_n": "Cancer - Ninguno",
    "f6_m": "VIH SIDA - Madre",
    "f6_p": "VIH SIDA - Padre",
    "f6_a": "VIH SIDA - Abuelos",
    "f6_h": "VIH SIDA - Hermanos",
    "f6_n": "VIH SIDA - Ninguno",
    "dpi": "DPI",
    "nombres": "Nombres",
    "apellidos": "Apellidos",
    "password": "Contrasena"
}

def traducir_historial(historial_json_str: str) -> str:
    """Convierte las claves tecnicas del formulario a texto legible para las IAs."""
    try:
        datos = json.loads(historial_json_str)
        lineas = []
        claves_a_ignorar = {"dpi", "nombres", "apellidos", "password"}
        for clave, valor in datos.items():
            if clave in claves_a_ignorar or not valor:
                continue
            etiqueta = TRADUCCION_HISTORIAL.get(clave, clave)
            lineas.append(f"- {etiqueta}: {valor}")
        return "\n".join(lineas) if lineas else "Sin datos de historial."
    except Exception:
        return historial_json_str  # Si falla, devuelve el original sin romper nada

def obtener_historial_unificado(usuario_id: int):
    """
    Obtiene el historial base del registro.
    (Modificado: Se eliminó la memoria de consultas previas por privacidad).
    """
    try:
        with sqlite3.connect("consultas.db") as conn:
            cursor = conn.cursor()
            
            # 1. Obtener el DPI (guardado en el campo email) y el historial base
            cursor.execute("""
                SELECT u.email, p.historial_medico 
                FROM usuarios u 
                LEFT JOIN pacientes p ON u.email = p.dpi 
                WHERE u.id = ?
            """, (usuario_id,))
            
            row = cursor.fetchone()
            if not row:
                return "Paciente nuevo sin antecedentes."
            
            raw = row[1] if row[1] else ""
            historial_base = traducir_historial(raw) if raw else "No proporcionado en el registro."
            
            # 2. Construir el bloque de contexto solo con el registro base
            texto = f"--- HISTORIAL BASE (REGISTRO) ---\n{historial_base}\n\n"
                
            return texto
    except Exception as e:
        print(f"❌ Error al unificar historial: {e}")
        return "Error al recuperar historial médico."
    


# ---------- Endpoints ----------
@app.post("/registro")
async def registro(u: RegistroUsuario):
    try:
        with sqlite3.connect("consultas.db") as conn:
            cursor = conn.cursor()
            
            # Tabla Usuarios (Auth)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE,
                    password TEXT
                )
            """)
            
            # Tabla Pacientes (Datos Médicos)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pacientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dpi TEXT UNIQUE,
                    nombres TEXT,
                    apellidos TEXT,
                    foto_frontal TEXT,
                    foto_posterior TEXT,
                    historial_medico TEXT
                )
            """)
            
            # Insertar en usuarios y obtener el ID generado
            password_cifrada = bcrypt.hashpw(u.password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            cursor.execute("INSERT INTO usuarios (email, password) VALUES (?, ?)", (u.dpi, password_cifrada))
            
            usuario_id = cursor.lastrowid  # <-- Obtenemos el ID para enviarlo al frontend
            
            # Insertar en pacientes
            cursor.execute("""
                INSERT INTO pacientes (dpi, nombres, apellidos, foto_frontal, foto_posterior, historial_medico)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (u.dpi, u.nombres, u.apellidos, u.foto_dpi, u.foto_dpi_posterior, u.historial_medico))
            
            conn.commit()
            
            # Retornamos el JSON con las variables y estructura que el frontend espera
            return {
                "estado": "exito",
                "mensaje": "Usuario Creado",
                "usuario_id": usuario_id
            }
            
    except sqlite3.IntegrityError:
        # En caso de que el DPI ya esté registrado
        return json_utf8({
            "estado": "error", 
            "mensaje": "Este DPI ya se encuentra registrado."
        }, status_code=400)
    except Exception as e:
        # Para cualquier otro error
        return json_utf8({
            "estado": "error", 
            "mensaje": str(e)
        }, status_code=400)

@app.post("/transcribir")
async def transcribir(request: Request):
    try:
        data = await request.json()
        audio_b64 = data.get("audio", "")
        if not audio_b64:
            return json_utf8({"error": "No se recibió audio"}, status_code=400)

        audio_bytes = base64.b64decode(audio_b64)
        audio_file = io.BytesIO(audio_bytes)
        audio_file.name = "audio.webm"

        transcript = openai.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            language="es"
        )

        texto = transcript.text.strip()
        print(f"🎤 Whisper transcribió: '{texto}'")
        return json_utf8({"texto": texto})

    except Exception as e:
        print(f"❌ Error en /transcribir: {e}")
        return json_utf8({"error": str(e)}, status_code=500)

@app.post("/login")
async def login(request: Request):
    data = await request.json()
    dpi_raw = data.get("dpi")
    password_raw = data.get("password")
    
    # 1. Limpiamos los datos: los forzamos a texto y les quitamos espacios extra
    dpi = str(dpi_raw).strip() if dpi_raw else ""
    password = str(password_raw).strip() if password_raw else ""
    
    print("\n" + "="*50)
    print(f"🔍 INTENTO DE LOGIN:")
    print(f"   - Frontend envió DPI: '{dpi}' (Original: {dpi_raw})")
    print(f"   - Frontend envió Password: '{password}'")
    
    try:
        with sqlite3.connect("consultas.db") as conn:
            cursor = conn.cursor()
            
            # 2. Vemos qué hay realmente en la tabla usuarios para comparar
            cursor.execute("SELECT id, email, password FROM usuarios")
            usuarios_bd = cursor.fetchall()
            print(f"🗄️ USUARIOS EN LA BD (id, dpi/email, password):")
            for u in usuarios_bd:
                print(f"   -> {u}")

            # 3. Hacemos la consulta usando los datos limpios
            cursor.execute("SELECT id, password FROM usuarios WHERE email = ?", (dpi,))
            row = cursor.fetchone()
            user = None
            if row and bcrypt.checkpw(password.encode("utf-8"), row[1].encode("utf-8")):
                user = (row[0],)
            
            if user:
                print(f"✅ LOGIN EXITOSO para usuario ID: {user[0]}")
                print("="*50 + "\n")
                cursor.execute("""
                    SELECT nombres, apellidos FROM pacientes WHERE dpi = ?
                """, (dpi,))
                paciente = cursor.fetchone()
                nombres = paciente[0] if paciente else ""
                apellidos = paciente[1] if paciente else ""
                return {
                    "estado": "exito",
                    "usuario_id": user[0],
                    "nombres": nombres,
                    "apellidos": apellidos
                }

            print("❌ LOGIN FALLIDO - No hubo coincidencia exacta en la consulta SQL")
            print("="*50 + "\n")
            return json_utf8({"error": "Credenciales inválidas"}, status_code=401)
            
    except Exception as e:
        print(f"⚠️ ERROR DE BASE DE DATOS EN LOGIN: {e}")
        return json_utf8({"error": f"Error interno: {str(e)}"}, status_code=500)

@app.post("/orquestador")
async def orquestador(request: Request):
    data = await request.json()
    usuario_id = data.get("usuario_id")
    mensaje = data.get("mensaje") # Motivo de consulta
    paso = data.get("paso")
    respuestas = data.get("respuestas")
    imagen_base64 = data.get("imagen")

    # 1. Obtener Memoria Unificada
    historial = obtener_historial_unificado(usuario_id)

    # --- FASE 1: ANÁLISIS INICIAL ---
    if paso == 1:
        # ChatGPT analiza el motivo + historial + imagen
        analisis = analizar_con_chatgpt(mensaje, imagen=imagen_base64, historial=historial)

        def extraer_preguntas(respuesta):
            try:
                # Limpiar la respuesta por si las IAs devuelven markdown
                limpio = respuesta.replace("```json", "").replace("```", "").strip()
                data_json = json.loads(limpio)
                return data_json.get("preguntas_clinicas", [])
            except:
                return []

        # DeepSeek y Groq generan preguntas técnicas basadas en el análisis de ChatGPT
        p1_raw = preguntas_deepseek(analisis)
        p2_raw = preguntas_groq(analisis)

        p1 = extraer_preguntas(p1_raw)
        p2 = extraer_preguntas(p2_raw)

        # Unificar preguntas (máximo 3)
        preguntas = list(dict.fromkeys(p1 + p2))[:3]            

        if not preguntas:
            preguntas = ["¿Desde cuándo siente estos síntomas?", "¿Ha tomado algún medicamento?", "¿El dolor se irradia a otra parte?"]

        return json_utf8({
            "tipo": "preguntas",
            "contenido": preguntas,
            "analisis_previo": analisis
        })

    # --- FASE 4: DIAGNÓSTICO Y GUARDADO ---
    else:
        print("Iniciando fase de diagnóstico...")

        analisis_previo = data.get("analisis_previo", "")
        
        contexto_final = f"""
            HISTORIAL: {historial}
            MOTIVO: {mensaje}
            RESPUESTAS: {respuestas}
            ANALISIS VISUAL PREVIO: {analisis_previo}

        """


        # Consultas técnicas
        d1 = diagnostico_deepseek(contexto_final)
        d2 = diagnostico_groq(contexto_final)
        
        # ChatGPT genera el mensaje final para el paciente
        final = analizar_con_chatgpt (
            datos_paciente=mensaje,
            historial= historial,
            r_deepseek=d1,
            r_groq=d2,
            imagen=imagen_base64,
        )  

        if not final:
                final = "Lo siento, hubo una interrupción al procesar los reportes médicos. Por favor, intenta enviar tu caso nuevamente."

        # Retorno directo al usuario (Bloque de almacenamiento eliminado por privacidad)
        return json_utf8({
            "tipo": "diagnostico",
            "respuesta": final
        })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)