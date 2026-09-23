import { getLocalStorageToken } from '../utils/token';


    document.addEventListener('DOMContentLoaded', function() {
        const adminButton = document.getElementById('admin');

        // Obtener el token del usuario actual
        const token = getLocalStorageToken();
        const jsonData = JSON.stringify({ token });
        
        // Realizar una solicitud al endpoint IsAdmin
        fetch('http://localhost:8000/isAdmin/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: jsonData,
        })
        .then(response => response.json())
        .then(data => {
            // Si el usuario no es administrador, ocultar el botón
            if (!data.is_admin) {
                adminButton.style.display = 'none';
            }
        })
        .catch(error => {
            console.error('Error al verificar si el usuario es administrador:', error);
        });
    });
