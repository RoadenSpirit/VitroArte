// En un archivo como checkAdmin.js
export async function checkAdminStatus(token) {
    try {
       const response = await fetch('http://localhost:8000/isAdmin/', {
         method: 'POST',
         headers: {
           'Content-Type': 'application/json',
         },
         body: JSON.stringify({ token }),
       });
       const data = await response.json();
       return data.is_admin;
    } catch (error) {
       console.error('Error al verificar si el usuario es administrador:', error);
       return false;
    }
   }