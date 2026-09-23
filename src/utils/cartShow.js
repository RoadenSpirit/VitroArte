import { getCart} from '../utils/carrito.js'
const cartItems = getCart()
  
  
// Seleccionamos el contenedor donde queremos mostrar los productos
const cartList = document.querySelector('.mt-8 ul')

// Iteramos sobre cada producto en el carrito
cartItems.forEach(product => {
   // Creamos los elementos HTML para cada producto
   const listItem = document.createElement('li')
   listItem.classList.add('flex', 'items-center', 'gap-4')

   const img = document.createElement('img')
   img.src = `http://127.0.0.1:8000/media/${product.imagen}`
   img.alt = product.nombre
   img.classList.add('size-16', 'rounded', 'object-cover')

   const divInfo = document.createElement('div')
   const h3 = document.createElement('h3')
   h3.textContent = product.nombre
   h3.classList.add('text-sm', 'text-gray-900')

   const price = document.createElement('p') // Elemento para el precio
   price.textContent = `$${product.precio}`
   price.classList.add('text-lg', 'text-black-900')

   divInfo.appendChild(h3)
   divInfo.appendChild(price) // Agregamos el precio al div

   // Creamos el botón que permitirá eliminar el producto del carrito
  const removeButton = document.createElement('button')
  removeButton.setAttribute('data-id', product.id);
  // Asignamos una clase a todos los botones de eliminar
  removeButton.classList.add('remove-button');

  removeButton.classList.add('text-gray-600', 'transition', 'hover:text-red-600')

  // Creamos un elemento span que contendrá el texto "Remove item"
  // Este texto no está oculto para los usuarios.
  

  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('xmlns', 'http://www.w3.org/2000/svg')
  svg.setAttribute('fill', 'none')
  svg.setAttribute('viewBox', '0 0 24 24')
  svg.setAttribute('stroke-width', '1.5')
  svg.setAttribute('stroke', 'currentColor')
  svg.setAttribute('class', 'h-4 w-4')

  const path = document.createElementNS('http://www.w3.org/2000/svg', 'path')
  path.setAttribute('stroke-linecap', 'round')
  path.setAttribute('stroke-linejoin', 'round')
  path.setAttribute('d', 'M14.74 9l-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 01-2.244 2.077H8.084a2.25 2.25 0 01-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 00-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 013.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 00-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 00-7.5 0')

  svg.appendChild(path)
  // Agregamos el SVG al botón
  removeButton.appendChild(svg)

  // Agregamos el botón al listItem
  listItem.appendChild(removeButton)

  listItem.appendChild(img)
  listItem.appendChild(divInfo)
  listItem.appendChild(removeButton)
  cartList.appendChild(listItem)
})

// cartShow.js



// Función para añadir los elementos del carrito al DOM
function addCartItemsToDOM() {
 cartItems.forEach(product => {
    // Código existente para crear y añadir elementos del carrito al DOM
    // ...
 })

 // Después de añadir todos los elementos del carrito al DOM,
 // llamamos a la función para manejar los eventos de clic en los botones de eliminar
 setupRemoveButtonEventListeners();
}

import { deleteProductFromCart } from "../utils/carrito.js"

// Función para manejar los eventos de clic en los botones de eliminar
function setupRemoveButtonEventListeners() {
 const deleteButtons = document.querySelectorAll('.remove-button');
 console.log(deleteButtons)
 const product = getCart()
 console.log(product)

 deleteButtons.forEach((button) => {
    button.addEventListener('click', () => {
      const id = button.getAttribute('data-id');
      console.log(id);
      deleteProductFromCart(id);
      
      // Recarga la página o actualiza la lista de productos según sea necesario
      //location.reload();
    });
 });
}

// Llamamos a la función para añadir los elementos del carrito al DOM
addCartItemsToDOM();