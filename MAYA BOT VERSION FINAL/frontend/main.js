const btnLeft = document.querySelector(".btn-left"),
      btnRight = document.querySelector(".btn-right"),
      slider = document.querySelector("#slider"),
      sliderSection = document.querySelectorAll(".slider-section");

// 🛡️ ESCUDO: Solo activamos el carrusel si los botones realmente existen en la página actual
if (btnLeft && btnRight && slider) {
    btnLeft.addEventListener("click", e => moveToLeft());
    btnRight.addEventListener("click", e => moveToRight());

    setInterval(() => {
        moveToRight();
    }, 7000);
}

let operacion = 0,
    counter = 0,
    widthImg = 100 / sliderSection.length;

function moveToRight() {
    if (counter >= sliderSection.length-1) {
        counter = 0;
        operacion = 0;
        slider.style.transform = `translate(-${operacion}%)`;
        slider.style.transition = "none";
        return;
    } 
    counter++;
    operacion = operacion + widthImg;
    slider.style.transform = `translate(-${operacion}%)`;
    slider.style.transition = "all ease 1s"
    
}  

function moveToLeft() {
    counter--;
    if (counter < 0 ) {
        counter = sliderSection.length-1;
        operacion = widthImg * (sliderSection.length-1)
        slider.style.transform = `translate(-${operacion}%)`;
        slider.style.transition = "none";
        return;
    } 
    operacion = operacion - widthImg;
    slider.style.transform = `translate(-${operacion}%)`;
    slider.style.transition = "all ease 1s"
    
    
}   


function openModal(img) {
    const modal = document.getElementById("myModal");
    const modalImg = document.getElementById("img01");
    modal.style.display = "block";
    modalImg.src = img.src;
    document.body.classList.add("modal-open");
    document.querySelector('.encabezado').classList.add('hidden');
    document.querySelector('footer').classList.add('hidden');
}

function closeModal() {
    const modal = document.getElementById("myModal");
    modal.style.display = "none";
    document.body.classList.remove("modal-open");
    document.querySelector('.encabezado').classList.remove('hidden');
    document.querySelector('footer').classList.remove('hidden');
}

// --- LÓGICA DE MEMORIA DEL CHAT ---
let faseActual = "inicio"; // Nos dice si estamos empezando o respondiendo
let motivoInicialGuardado = ""; // Aquí guardaremos el primer mensaje del paciente

async function enviarMensaje() {
    const input = document.getElementById("mensaje");
    const chat = document.getElementById("chat");
    const mensaje = input.value;

    if (!mensaje) return;

    // 1. Mostrar mensaje del usuario (Forma SEGURA, sin innerHTML +=)
    const pUser = document.createElement("p");
    pUser.innerHTML = "<b>Tú:</b> " + mensaje;
    chat.appendChild(pUser);
    
    input.value = ""; 
    chat.scrollTop = chat.scrollHeight;

    // 2. Recuperar el DPI del paciente
    const miDpi = localStorage.getItem("dpiUsuario") || "Desconocido";

    // 3. Preparar la caja con los datos para el servidor
    const formData = new FormData();
    formData.append("dpi", miDpi);

    // 🧠 EL SECRETO: ¿En qué fase de la consulta estamos?
    if (faseActual === "inicio") {
        motivoInicialGuardado = mensaje;
        formData.append("datos_paciente", motivoInicialGuardado);
        formData.append("respuestas_seguimiento", ""); 
    } else if (faseActual === "respondiendo") {
        formData.append("datos_paciente", motivoInicialGuardado);
        formData.append("respuestas_seguimiento", mensaje); 
    }

    try {
        // 4. Ponemos un mensaje de carga visual (Forma SEGURA)
        const pCarga = document.createElement("p");
        pCarga.style.color = "gray";
        pCarga.innerHTML = "<i>Maya está analizando...</i>";
        chat.appendChild(pCarga);
        chat.scrollTop = chat.scrollHeight;

        // 5. Enviar al Cerebro
        const response = await fetch("http://127.0.0.1:8000/orquestador", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        // 6. Borramos el mensaje de carga con seguridad
        if (chat.contains(pCarga)) {
            chat.removeChild(pCarga);
        }

        // 7. Actuar según lo que responda el Cerebro
        if (data.tipo === "preguntas") {
            const listaPreguntas = data.contenido.join("<br> • ");
            
            const pMaya = document.createElement("p");
            pMaya.innerHTML = "<b>Maya:</b> Para darte un diagnóstico preciso, respóndeme esto en un solo mensaje:<br> • " + listaPreguntas;
            chat.appendChild(pMaya);
            
            faseActual = "respondiendo"; 
        } 
        else if (data.tipo === "diagnostico") {
            const respuestaSegura = data.respuesta || "Lo siento, no pude generar un diagnóstico.";
            window.diagnosticoActual = respuestaSegura;

            // Mensaje de Maya
            const pDiagnostico = document.createElement("p");
            pDiagnostico.style.marginBottom = "10px";
            pDiagnostico.innerHTML = "<b>Maya:</b> " + respuestaSegura;
            chat.appendChild(pDiagnostico);

            // Botón PDF
            const btn = document.createElement("button");
            btn.type = "button"; // ✨ SÚPER IMPORTANTE: Evita que el navegador recargue la página
            btn.innerText = "Descargar Orientación PDF";
            btn.style.marginTop = "10px";
            btn.style.padding = "10px 20px";
            btn.style.background = "#005bc5";
            btn.style.color = "white";
            btn.style.border = "none";
            btn.style.borderRadius = "5px";
            btn.style.cursor = "pointer";
            btn.style.fontWeight = "bold";

            btn.onclick = function() {
                if (typeof generarPDF === "function") {
                    generarPDF(window.diagnosticoActual);
                } else {
                    alert("Error: La función de PDF no está lista.");
                }
            };

            chat.appendChild(btn);
            chat.scrollTop = chat.scrollHeight;

            faseActual = "inicio";
        }
        else if (data.tipo === "error") {
            const pError = document.createElement("p");
            pError.style.color = "red";
            pError.innerHTML = "<b>Maya:</b> Ocurrió un problema: " + (data.respuesta || "Error desconocido");
            chat.appendChild(pError);
            faseActual = "inicio";
        }

        chat.scrollTop = chat.scrollHeight;

    } catch (error) {
        console.error("Error en el fetch:", error); 
        const pCatch = document.createElement("p");
        pCatch.style.color = "red";
        pCatch.innerHTML = "⚠️ Error conectando con el servidor. Revisa tu conexión.";
        chat.appendChild(pCatch);
        faseActual = "inicio";
    }
}
