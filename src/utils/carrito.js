// carrito.js

// Función para obtener el ID del producto de la URL
export function obtenerIdProducto() {
  const url = new URL(window.location.href);
  const pathSegments = url.pathname.split('/');
  // Asumiendo que el ID del producto es el último segmento de la URL
  const idProducto = pathSegments[pathSegments.length - 1];
  return idProducto;
}

async function obtenerDetallesProducto(idProducto) {
  try {
      const response = await fetch(`http://localhost:8000/producto/${idProducto}`);
      if (!response.ok) {
          throw new Error('Error al obtener los detalles del producto');
      }
      const producto = await response.json();
      console.log('Detalles del producto:', producto);
      // Aquí puedes hacer lo que necesites con los detalles del producto
      return producto;
  } catch (error) {
      console.error('Error al obtener los detalles del producto:', error);
  }
}


const CART = 'cart'

export const addToCart = (product) => {
  const cart = window.localStorage.getItem(CART);
  const { amount } = product;
  if (!amount) product.amount = 1;
  const cartObject = cart ? JSON.parse(cart) : [];

  if (cartObject[0] === null) {
      console.log("HOLA :D")
     // Si el carrito no existe, crea uno nuevo con el producto
      window.localStorage.setItem(
       CART,
       JSON.stringify([product])
     );

     
  } else {
     // Si el carrito existe, agrega el producto al carrito existente
     const cartObject = JSON.parse(cart);
     const found = cartObject.find((value) => value.id === product.id);
 
     if (found) {
       // Si el producto ya está en el carrito, actualiza la cantidad
       found.amount += product.amount;
     } else {
       // Si el producto no está en el carrito, lo agrega
       cartObject.push(product);
     }
 
     window.localStorage.setItem(
       CART,
       JSON.stringify(cartObject)
     );
  }
 };

export const updateAmountCart = (id, amount) => {
  const cartObject = getCart()

  const newCart = cartObject.map(prod => {
    if(prod.id === id) prod.amount = amount
    return prod
  })

  window.localStorage.setItem(CART, JSON.stringify(newCart))
}


export const deleteProductFromCart = (id) => {
  const cartObject = getCart()
 
  const newCart = cartObject.map((prod) => {
    console.log(prod);
    if(prod.id != id)
      return prod
  })

  window.localStorage.setItem(CART, JSON.stringify(newCart))

}


export const clearCart = () => {
  window.localStorage.removeItem(CART)
}

export const productIsInCart = (prodId) => {
  const cart = getCart()
  const found = cart.find((prod) => prod.id === prodId)
  if(found) return true
  return false

}


export const getCart = () => {
  const cart = window.localStorage.getItem(CART)
  if(!cart) return []
  return JSON.parse(cart)
}

