# 📐 Especificación Técnica de Arquitectura Web: VitroArte
**Archivo:** `ARQUITECTURA_WEB.spec.md`  
**Metodología:** SDD (Spec-Driven Development)  
**Público Objetivo:** Mercado hispanohablante (Cuba, República Dominicana, Caribe).  
**Enfoque de Diseño:** Impeccable Design System (Editorial, Artesanal de Lujo, Sin Duplicaciones).

---

## 1. Esquema Canónico de Rutas (3 Pilares)

1. **`/` (Inicio - Storytelling Editorial):**
   - Presentación de marca, oficio de 14 años en Camagüey.
   - Selección curada de 3 piezas de catálogo destacadas.
   - Vitrales patrimoniales: Caso de éxito Restaurante 1800 (Plaza San Juan de Dios).
   - El Oficio: Técnicas Tiffany, emplomado y soldadura de estaño con fotografías reales del proceso.
   - Call-To-Action doble: "Ver Catálogo" y "Solicitar Proyecto a Medida".

2. **`/catalogo` (Catálogo de Piezas Fijas & Únicas):**
   - Reemplaza la ruta antigua `/Shop`.
   - Grid armónico controlado con proporciones uniformes (`aspect-[4/5]` y `aspect-square`).
   - Filtros: "Todas", "Lámparas", "Cristalería".
   - Integración con Drawer del Carrito y checkout por ticket `#VA-XXXX` derivado a WhatsApp.

3. **`/encargos` (Servicios a Pedido y Proyectos Arquitectónicos):**
   - Página dedicada para clientes que buscan obras personalizadas, vitrales arquitectónicos, luminarias de gran formato o restauración.
   - Guía visual del proceso de encargo: De la idea/plano al corte, emplomado e instalación.
   - Formulario estructurado de solicitud con campos específicos (dimensiones, entorno, estilo) conectado al flujo de WhatsApp.

4. **`/producto/[product]` (Ficha Técnica Canónica):**
   - Detalle de piezas de catálogo con visor de fotos, especificaciones técnicas artesanales y botón para agregar al carrito multimoneda.

---

## 2. Curaduría y Regla Estricta de Fotografía

- **Regla Inviolable:** Ninguna imagen puede aparecer en más de una sección de la misma página.
- **Asignación de Activos:**
  - `Hero (Inicio)`: Pieza emblemática única (Lámpara encendida en penumbra).
  - `Catálogo Destacado (Inicio)`: 3 piezas específicas distintas del Hero.
  - `Caso Patrimonial`: Vitral Restaurante 1800 (`Vitral_arreglado/IMG1.jpg`).
  - `Proceso Artesanal`: Fotos de detalle del taller (`ProdoIMG2.jpg` y macro de soldadura).
  - `Catálogo General`: Cada producto en `productos.json` tiene su foto exclusiva sin reciclar fotos de ambientación.

---

## 3. Criterios de Aceptación (DoD)

1. Rutas `/catalogo` y `/encargos` creadas y enrutadas en la barra de navegación `Nav.astro` y en el `Footer.astro`.
2. Eliminación completa de la ruta `/Shop` y de las anclas hash confusas en la navegación.
3. El `index.astro` no repite ninguna imagen entre sus secciones.
4. El catálogo `/catalogo` mantiene un grid sin desajustes de altura ni saltos bruscos.
5. `astro check` y `npm run build` pasan limpios sin advertencias de rutas o módulos.
