# 🏛️ Documento de Requisitos Funcionales y Especificación de Proyecto: VitroArte

**Fecha:** Octubre 2026  
**Metodología:** SDD (Spec-Driven Development)  
**Sistema de Diseño:** Impeccable Design System v4.0.4  
**Dominio & Hosting:** Despliegue estático en Hostinger / Dominio propio (`git@github.com:RoadenSpirit/VitroArte.git`) con microservicio backend en VPS `carmay-dev` (`carmayn8n.cloud` / WhatsApp `localhost:3000`).

---

## 1. Visión y Modelo del Negocio

VitroArte es un taller artesanal de autor con sede en Camagüey (más de 14 años de oficio) especializado en iluminación, cristalería de lujo y vitrales emplomados tradicionales.

### Dos Líneas Comerciales Claras:
1. **Catálogo de Piezas Fijas (Lámparas y Cristalería):**
   - Diseños cerrados de autor creados con materiales nobles (cristal texturizado, cañuelas de plomo, soldadura de estaño, cobre).
   - Piezas únicas o de tirada limitada que se compran directamente añadiéndolas al carrito interactivo.
2. **Obras y Vitrales por Encargo (Arquitectura y Patrimonio):**
   - No tienen precio fijo inmediato ni botón de compra directa.
   - Se canalizan mediante un formulario guiado donde el cliente especifica dimensiones, entorno (residencia, restaurante, hotel) y estilo para recibir cotización personalizada.

---

## 2. Requisitos Funcionales del Sistema (FR)

### FR-01: Navegación Editorial y Experiencia de Marca (Landing Page `/`)
- **FR-01.1 (Hero de Autor):** Presentación del taller, lema de autor, tríptico equilibrado de obras y llamadas a la acción primarias ("Explorar Colección" y "Solicitar Encargo").
- **FR-01.2 (Catálogo Selecto):** Exposición curada de 3 piezas exclusivas con renderizado de imagen de alto impacto y link directo a `/producto/[id]`.
- **FR-01.3 (Propuesta de Valor):** 3 pilares clave del taller: oficio artesanal, técnica emplomada y atención directa.
- **FR-01.4 (Caso de Éxito Patrimonial):** Sección destacada de obra arquitectónica (Restaurante 1800 en Plaza San Juan de Dios, Camagüey).
- **FR-01.5 (Archivo Visual & Galería):** Muestra fotográfica de vitrales realizados.
- **FR-01.6 (Formulario de Encargos):** Captura de nombre, teléfono/WhatsApp, tipo de solicitud y medidas aproximadas, con fallback directo a WhatsApp Web.

### FR-02: Catálogo Dinámico e Interactivo (`/Shop`)
- **FR-02.1 (Filtros por Categoría en Cliente):** Botones de conmutación instantánea ("Todos", "Lámparas", "Cristalería", "Vitrales por Encargo") sin refrescar la página.
- **FR-02.2 (Layout Masonry estilo Pinterest):** Distribución asimétrica con `columns-2 md:columns-3 lg:columns-4` que respeta la proporción original de cada pieza (`aspect-[3/4]`, `aspect-[4/5]`, `aspect-[1/1]`).
- **FR-02.3 (Etiquetado Visual):** Badges distintivos automáticos: "Única" para piezas de catálogo y "Encargo" para vitrales.
- **FR-02.4 (Banner de Proyecto a Medida):** Módulo inferior para derivar visitantes con requerimientos arquitectónicos especiales.

### FR-03: Ficha Técnica Canónica de Producto (`/producto/[product]`)
- **FR-03.1 (Rutas Estáticas):** Generación en tiempo de compilación (`getStaticPaths`) a partir de `src/data/productos.json`.
- **FR-03.2 (Galería de Fotografías):** Selector de miniaturas con cambio instantáneo de la imagen principal.
- **FR-03.3 (Especificaciones Artesanales):** Tabla con técnica empleada, dimensiones, materiales, tipo de soquete/foco y estado de disponibilidad.
- **FR-03.4 (Acción de Compra / Cotización):**
  - Para lámparas/cristalería: Botón interactivo "Añadir a la Solicitud" que actualiza el store y abre el Drawer.
  - Para vitrales: Botón "Solicitar Cotización a Medida" que precompleta el formulario de encargo.

### FR-04: Carrito Multimoneda y Generador de Tickets (`CartDrawer`)
- **FR-04.1 (Persistencia en LocalStorage):** Almacenamiento seguro en cliente sin necesidad de registro ni cookies intrusivas.
- **FR-04.2 (Soporte Multimoneda Reactivo):**
  - Selector global en barra de navegación: **USD ($)**, **EUR (€)** y **CUP ($)**.
  - Conversión en tiempo real con recálculo automático de totales y subtotales.
- **FR-04.3 (Control de Cantidad y Eliminación):** Modificación de unidades (+/-) o vaciado de ítems.
- **FR-04.4 (Empty State Editorial):** Mensaje visual refinado cuando la solicitud está vacía, con botón hacia el catálogo.
- **FR-04.5 (Generación de Ticket de Compra):**
  - Emite un código único (#VA-XXXX).
  - Prepara mensaje formateado con ítems, moneda, subtotal y datos del cliente.
  - Notifica a la API del backend y abre la conversación con el vendedor en WhatsApp.

---

## 3. Requisitos No Funcionales (NFR) y Arquitectura

- **NFR-01 (Rendimiento y Carga):** Astro SSG con 0 KB de JavaScript innecesario en páginas informativas.
- **NFR-02 (Tipografía y Estética de Autor):** Precarga de fuentes locales `Goodnight London Sans` y `Silver Buttercup` con `font-display: swap`.
- **NFR-03 (Microservicio Backend Ligero):** FastAPI en Python corriendo bajo `systemd` en VPS `carmay-dev` consumiendo < 45 MB RAM.
- **NFR-04 (Notificaciones en Tiempo Real):** Conexión HTTP local hacia `baileys-sales-api` (puerto 3000) usando header de seguridad `x-api-key`.

---

## 4. Estado de Fixes Completados

- [x] Corrección de advertencia ESM en `tailwind.config.mjs` (`export default`).
- [x] Normalización de ruta canónica de productos (`/producto/[product]`).
- [x] Implementación de Empty State de autor en el Drawer de compras.
- [x] Inclusión de precarga (`<link rel="preload">`) de tipografías en `Layout.astro`.
- [x] Mejora de foco y bordes accesibles en formularios (`Contact.astro` y `CartDrawer.astro`).
- [x] Verificación de compilación estricta con `astro check` (0 errores, 0 warnings).

---

## 5. Próximos Pasos de Trabajo (Roadmap Técnico)

1. **Especificación Técnica del Microservicio (`backend.spec.md`):**
   - Modelo de datos SQLite para persistir pedidos y cotizaciones.
   - Integración con el contenedor `baileys-sales-api` en `http://localhost:3000`.
   - Reglas de reintento si WhatsApp no responde.
2. **Configuración de Caddy / Dominio de API:**
   - Exponer los endpoints seguros `/api/tickets` y `/api/encargos` a través de Caddy.
3. **Certificación y Pruebas End-to-End:**
   - Prueba real de envío de un ticket de prueba desde la interfaz web hacia el WhatsApp del taller.
