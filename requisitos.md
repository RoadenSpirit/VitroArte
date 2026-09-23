# Requisitos del Proyecto: VitroArte (Tienda de Iluminación y Cristalería)

## Visión del Proyecto y Modelo Comercial
VitroArte es una marca de diseño y manufactura artística de iluminación, cristalería y vitrales emplomados de autor.
- **Lámparas y Cristalería:** Diseños cerrados de autor con piezas fijas (no personalizables). El cliente puede añadirlas al carrito y comprar las unidades disponibles.
- **Vitrales:** Piezas exclusivas y obras artísticas bajo encargo. El cliente completa una solicitud detallando medidas, entorno y concepto deseado.
- **Flujo de Venta y Tickets:**
  1. El cliente selecciona productos fijos en el carrito o envía una solicitud de encargo de vitral.
  2. La web genera un **Ticket de Compra / Encargo** único con el detalle completo y precios (soporte multimoneda: USD / EUR / CUP).
  3. El ticket se envía al backend y genera una notificación directa hacia el vendedor mediante el contenedor Docker **`baileys-sales-api`** (WhatsApp en puerto 3000).
  4. La web ofrece al cliente la opción de abrir una conversación directa en WhatsApp prellenada con su código de ticket para acordar pago y despacho personalizado.

## Arquitectura del Sistema
- **Frontend / Catálogo:** Astro SSG + Tailwind CSS (desplegado en Hostinger Web Apps o estático).
- **Catálogo de Datos:** `src/data/productos.json` y Markdown (sin sobrecarga de base de datos SQL para el catálogo).
- **Microservicio Backend (VPS):** FastAPI ultraligero (< 45MB RAM) gestionado por Caddy / Uvicorn.
- **Canal de Notificaciones:** Integración directa por red local con `baileys-sales-api` (WhatsApp API ya activa en VPS).
- **Sistema de Diseño (Impeccable):** Documentado con `PRODUCT.md` y `DESIGN.md` con detección automática de anti-patrones y tokens normativos.

---

## Características Pendientes

### Fase 1: Planificación y Requisitos Detallados
- [x] Definición del modelo comercial (Venta con Carrito + Tickets de compra WhatsApp + Encargos de Vitrales).
- [x] Definición de catálogo fijo (lámparas no personalizables) vs encargos abiertos (vitrales).
- [x] Especificación de política multimoneda (USD / EUR / CUP).
- [x] Identificación de infraestructura de notificación (`baileys-sales-api` en puerto 3000 de la VPS).
- [x] Aprobación formal de los requisitos y arquitectura.

### Fase 2: Curaduría de Datos y Activos
- [x] Extraer y clasificar imágenes en alta calidad desde `VitroArteWeb` y `VitroArteToProd` (Lámparas, Cristalería, Vitrales).
- [x] Crear el esquema y base de datos local `src/data/productos.json` (id, nombre, categoría, dimensiones, técnica, precio, moneda, fotos, stock/estado).
- [x] Redactar las fichas técnicas artesanales y textos de autor para cada pieza fija y de vitral.

### Fase 3: Frontend Astro + Tailwind (Hostinger)
- [x] Inicializar la estructura limpia rescatando y modernizando los componentes visuales existentes (`Hero`, `BannerAbout`, `Gallery`, `Movieprincipal`, `Card`, `Best`, `Nav`, `Footer`).
- [x] Desarrollar Layout principal con selector de moneda (USD/EUR/CUP) y Drawer lateral del carrito interactivo.
- [x] Desarrollar Catálogo interactivo (`/Shop`) con filtrado por categoría (Todos, Lámparas, Cristalería, Vitrales).
- [x] Desarrollar Ficha dinámica de Producto (`/ProductOverbiew/[product]`) con galería de fotos, ficha técnica y botón de carrito o encargo.
- [x] Desarrollar Formulario de encargo personalizado de vitrales con canalización formateada a WhatsApp.
- [x] Desarrollar generación automática de Ticket de Compra (`#VA-XXXX`) desde el Carrito con derivación directa a WhatsApp.
- [x] Compilación estática de producción verificada (`astro check && astro build` exitoso).
- [x] Establecer esquema de trabajo del skill Impeccable (`PRODUCT.md`, `DESIGN.md`).
- [x] Corrección y simplificación de Card: se eliminó el swap de imagen, manteniendo únicamente zoom suave (`scale-105`) con protagonismo absoluto a la imagen pura y barra de información ultra-compacta.
- [x] Reducción armónica de escalas y fuentes exageradas en toda la web (Hero, BannerAbout, Galería, Movieprincipal, index, Shop).
- [x] Reconfiguración del catálogo estilo Pinterest con densidad mejorada (`columns-2 md:columns-3 lg:columns-4`) y márgenes mínimos (`gap-3`) para un blend visual orgánico y continuo entre fotografías.

### Fase 4: Microservicio FastAPI (VPS)
- [ ] Crear estructura del microservicio en carpeta `backend/` con `FastAPI` y dependencias mínimas (`pydantic`, `httpx`).
- [ ] Implementar endpoint `POST /api/tickets`: Recibe el ticket, lo guarda en SQLite local mínimo y lo despacha a `baileys-sales-api:3000`.
- [ ] Implementar endpoint `POST /api/encargos`: Recibe solicitudes de vitrales a medida y notifica por WhatsApp.
- [ ] Configurar CORS y proxy inverso en Caddy para exponer la API pública de forma segura.

### Fase 5: Verificación y Despliegue
- [ ] Pruebas end-to-end de envío de cotizaciones desde el frontend hacia el microservicio.
- [ ] Sincronización continua de cambios a GitHub `RoadenSpirit/VitroArte` y verificación en vivo en Hostinger.

---

## Características Completadas
- [x] Diagnóstico de recursos de la VPS (CPU, memoria swap y procesos activos analizados).
- [x] Análisis a fondo de los 3 repositorios legados (`VitroArteWeb`, `VitroArteTienda`, `VitroArteToProd`).
- [x] Selección del stack tecnológico híbrido optimizado (Astro SSG + FastAPI ultraligero).
- [x] Creación del archivo base `requisitos.md` respetando la regla innegociable del proyecto.
- [x] Migración y reutilización de todos los componentes visuales y fotografías originales sin empezar de cero.
- [x] Sistema multimoneda dinámico y carrito con tickets de WhatsApp operativos.
- [x] Limpieza profunda de anti-patrones de diseño y activos placeholders.
- [x] Integración formal del flujo de trabajo Impeccable (tokens, producto, detector sin fallos).
- [x] Simplificación de cards (imagen pura + hover scale suave) y ajuste de escala global.
- [x] Catálogo Pinterest de alta densidad con márgenes mínimos para mezclar fotos orgánicamente.
