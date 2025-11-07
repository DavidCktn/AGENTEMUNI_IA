// Espera a que todo el HTML se haya cargado completamente antes de ejecutar el código
document.addEventListener("DOMContentLoaded", function () {
    
    // Obtiene referencias a los elementos del DOM que vamos a usar
    const enviarBtn = document.getElementById("enviar");           // Botón de enviar
    const inputMensaje = document.getElementById("mensaje");       // Campo de texto donde el usuario escribe
    const chatBox = document.getElementById("chat-box");           // Contenedor donde aparecen los mensajes

    // Función que agrega un mensaje visual al chat
    function agregarMensaje(mensaje, tipo) {
        // Crea un nuevo elemento div para el mensaje
        const div = document.createElement("div");
        
        // Agrega clases de Bootstrap para darle estilo básico
        // "my-2" = margen vertical, "p-2" = padding, "rounded" = bordes redondeados
        div.classList.add("my-2", "p-2", "rounded");

        // Si el mensaje es del usuario
        if (tipo === "usuario") {
            // Agrega clases de Bootstrap:
            // "bg-primary" = fondo azul, "text-white" = texto blanco
            // "align-self-end" = alinea el mensaje a la derecha
            div.classList.add("bg-primary", "text-white", "align-self-end");
        } else {
            // Si es del bot, usa estilo diferente:
            // "bg-light" = fondo gris claro, "border" = borde
            // Se alinea a la izquierda por defecto
            div.classList.add("bg-light", "border");
        }

        // Coloca el texto del mensaje dentro del div
        div.textContent = mensaje;
        
        // Agrega el div al contenedor del chat
        chatBox.appendChild(div);
        
        // Hace scroll automático hacia abajo para mostrar el mensaje más reciente
        // scrollTop = posición del scroll, scrollHeight = altura total del contenido
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    // Función asíncrona que envía el mensaje al servidor y recibe la respuesta
    async function enviarMensaje() {
        // Obtiene el texto del input y elimina espacios en blanco al inicio/final
        const mensaje = inputMensaje.value.trim();
        
        // Si el mensaje está vacío, no hace nada
        if (mensaje === "") return;

        // Muestra el mensaje del usuario en el chat con un emoji
        agregarMensaje("👤 " + mensaje, "usuario");
        
        // Limpia el campo de texto para que el usuario pueda escribir otro mensaje
        inputMensaje.value = "";

        // Envía el mensaje al servidor usando fetch (petición HTTP POST)
        const respuesta = await fetch("/preguntar", {
            method: "POST",                                    // Método HTTP
            headers: { "Content-Type": "application/json" },   // Indica que enviamos JSON
            body: JSON.stringify({ mensaje: mensaje })         // Convierte el mensaje a formato JSON
        });

        // Espera y convierte la respuesta del servidor de JSON a objeto JavaScript
        const data = await respuesta.json();
        
        // Muestra la respuesta del bot en el chat con un emoji de robot
        // data.respuesta contiene el texto que devolvió el servidor
        agregarMensaje("🤖 " + data.respuesta, "bot");
    }

    // Agrega un evento al botón de enviar
    // Cuando se hace clic, ejecuta la función enviarMensaje
    enviarBtn.addEventListener("click", enviarMensaje);
    
    // Agrega un evento al campo de texto
    // Cuando se presiona una tecla, verifica si es Enter
    inputMensaje.addEventListener("keypress", (e) => {
        // Si la tecla presionada es Enter, envía el mensaje
        // Esto permite enviar mensajes presionando Enter en lugar de hacer clic
        if (e.key === "Enter") enviarMensaje();
    });
});