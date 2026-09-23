import {getCart} from "../utils/carrito"
import {getLocalStorageToken} from "../utils/token"


// Asumiendo que tienes un botón de Checkout con un ID específico
const checkoutButton = document.querySelector('#checkoutButton');

const token = getLocalStorageToken()



checkoutButton.addEventListener('click', async (event) => {
 event.preventDefault(); // Previene la acción predeterminada del botón

 // Obtener los datos del carrito
 const cartItems = getCart();
 // Preparar los datos de la orden
 const orderData = {
  idCliente: token,
  detalle_ordenes: cartItems.map(item => ({ producto: item.id , })),
};

 // Convertir el objeto a una cadena JSON
 const jsonData = JSON.stringify(orderData);

 console.log(jsonData)
 try {
    const response = await fetch('http://localhost:8000/ordenes/list/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      
      },
      body: jsonData,
    });

    if (!response.ok) {
      throw new Error('Error al crear la orden');
    }

    const data = await response.json();
    console.log('Orden creada con éxito:', data);
    // Aquí puedes redirigir al usuario a otra página o mostrar un mensaje de éxito
 } catch (error) {
    console.error('Error:', error);
    // Aquí puedes manejar el error, por ejemplo, mostrando un mensaje al usuario
 }
});