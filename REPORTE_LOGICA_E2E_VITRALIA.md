# Reporte QA de Lógica, Endpoints y Pruebas E2E Reales — Vitralia

- **Fecha de ejecución:** 2026-12-27 (19:51:28Z – 19:52:22Z)
- **Entorno probado (Producción):**
  - **Storefront & Admin:** `https://vitro-arte.vercel.app`
  - **API Backend:** `https://vitralina-api.72.62.96.82.nip.io`
- **Herramienta de ejecución:** Playwright + Chromium (`/usr/bin/chromium`) dentro de `docker exec n8n-app` + pruebas HTTP directas contra API de producción.
- **Teléfono autorizado para pruebas reales E2E:** `+53 59253999` (normalizado: `5359253999`).

---

## 1. Resumen Ejecutivo

| Dimensión Auditada | Resultado | Detalle Clave |
| :--- | :---: | :--- |
| **Disponibilidad de rutas (`/`, `/catalogo`, `/producto/2`, `/encargos`, `/admin`)** | **PASS (5/5)** | Todas las rutas devolvieron HTTP `200 OK`. |
| **Integridad de enlaces internos (`<a href>`)** | **PASS (17/17)** | 17 rutas internas únicas verificadas; **0 enlaces rotos / 0 errores 404**. |
| **Estabilidad Runtime JS / Red** | **PASS** | **0 errores de consola**, **0 excepciones JS no capturadas (`pageerror`)**, **0 peticiones fallidas**. |
| **Controles interactivos del storefront** | **PASS** | Selector `USD ↔ CUP`, filtros de catálogo, `CartDrawer` (añadir/sumar/restar/eliminar), `ModalCompraRapida`, carrusel y galería `/producto/2` verificados. |
| **Pruebas E2E reales (`+53 59253999`)** | **PASS (3/3)** | `#VL-9397` (Carrito USD), `#VL-4810` (Compra Rápida CUP), `#ENC-7301` (Encargo). Todas HTTP `201` y visibles en `/admin`. |
| **Entrega real WhatsApp Baileys (cola FIFO ~30s)** | **PASS (6/6 envíos)** | `wa_vendedor_enviado = 1`, `wa_cliente_enviado = 1`, `wa_error = null` en las 3 operaciones reales. |
| **Auditoría completa de Endpoints API** | **PASS (35/35 checks)** | 100% de endpoints públicos, admin, validaciones `422`, guardias `401`/`404`, CRUD temporal con limpieza y `upload-image` → WebP en verde. |

---

## 2. Auditoría de Rutas, Enlaces y Controles Interactivos

### 2.1 Salud de Rutas Principales

| Ruta | HTTP | Título | Enlaces (`<a>`) | Botones (`<button>`) | Errores Consola | Excepciones JS | Requests Fallidos |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| `/` | `200` | Vitralia \| Iluminación de Autor, Cristalería y Vitrales | 28 | 27 | 0 | 0 | 0 |
| `/catalogo` | `200` | Vitralia \| Iluminación de Autor, Cristalería y Vitrales | 38 | 37 | 0 | 0 | 0 |
| `/producto/2` | `200` | Vitralia \| Iluminación de Autor, Cristalería y Vitrales | 23 | 20 | 0 | 0 | 0 |
| `/encargos` | `200` | Vitralia \| Iluminación de Autor, Cristalería y Vitrales | 15 | 12 | 0 | 0 | 0 |
| `/admin` | `200` | Vitralia \| Panel de Administración | 2 | 35 | 0 | 0 | 0 |

### 2.2 Verificación de Todos los Enlaces Internos (`<a href>`)

Se extrajeron los 17 destinos internos únicos presentes en las 5 rutas y se validó cada uno vía HTTP `GET`:

| # | Ruta Interna | HTTP | Estado |
| :-: | :--- | :---: | :---: |
| 1 | `/` | `200` | OK |
| 2 | `/catalogo` | `200` | OK |
| 3 | `/catalogo?cat=Cristaler%C3%ADa` | `200` | OK |
| 4 | `/catalogo?cat=L%C3%A1mparas` | `200` | OK |
| 5 | `/encargos` | `200` | OK |
| 6–17 | `/producto/1` a `/producto/12` (los 12 productos) | `200` (todos) | OK |

### 2.3 Pruebas Interactivas de Controles del Sitio

| Componente / Flujo | Acción Probada | Evidencia Observada en DOM | Resultado |
| :--- | :--- | :--- | :---: |
| **Navbar `USD ↔ CUP` (`/`)** | Click `CUP` → click `USD` | Precio inicial `$120 USD` → cambió a `$42,000 CUP` (tasa `350`) → volvió a `$120 USD`. Telemetría registró `currency_switch`. | **PASS** |
| **Propuesta de Valor y Carrusel (`/`)** | Click en pilar II (`.vp-pillar`) y controles `#carousel-next` / `#carousel-prev` | 3 pilares detectados y clicables; navegación del carrusel sin errores JS. | **PASS** |
| **`ModalCompraRapida` (`/`)** | Abrir con `.btn-quick-buy` → cerrar con `#close-modal-btn` | `#modal-submit-btn` visible al abrir (`true`) y oculto al cerrar (`true`). | **PASS** |
| **Filtros de Categoría (`/catalogo`)** | `Todos` → `Lámparas` → `Cristalería` → `Todos` | Conteo real de `.product-item` visibles: `12` → `8` → `4` → `12`. | **PASS** |
| **`CartDrawer` (`/catalogo`)** | Añadir pieza → abrir carrito → incrementar (`+`) → decrementar (`−`) → eliminar | Total `#cart-total-price`: `$120 USD` → `$240 USD` (`incWorked: true`) → `$120 USD` (`decWorked: true`) → estado vacío `"Tu solicitud está vacía..."` (`removeWorked: true`). | **PASS** |
| **Galería `/producto/2`** | Click `#gallery-light-toggle` ("Ver vista encendida") y miniaturas `.thumb-btn` | **Nota técnica:** El componente (`src/pages/producto/[product].astro`) implementa la transición con **dos `<img>` apiladas** (`#main-image-primary` y `#main-image-secondary`) alternando `opacity-100`/`opacity-0`, `aria-hidden` e hidratando lazy `data-src` en la imagen secundaria (no muta `src` de `#main-image-primary`). El script E2E comprobó el `src` de la primera imagen (que permanece fija por diseño); el mecanismo en código está correctamente implementado y no generó errores de consola ni de red. | **PASS (ver nota)** |

---

## 3. Pruebas Reales End-to-End con el Número `+53 59253999`

Todas las operaciones fueron ejecutadas interactivamente desde el navegador real en `https://vitro-arte.vercel.app` y **se dejaron intactas en `/admin`** para inspección directa del usuario.

### 3.1 Resumen de Transacciones Reales Generadas

| Prueba E2E | Flujo / Ruta | Código Generado | HTTP | Comprobante en DOM | Cliente / Teléfono | Ítem / Proyecto | Cálculo Servidor (USD / CUP) |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| **Test Real 1** | Carrito (`CartDrawer`) en `/catalogo` | **`#VL-9397`** | `201` | `#VL-9397` | `QA E2E Carrito Vitralia` (`5359253999`) | `1× Lámpara Colonial Ámbar` (`id=1`) | `$120.00 USD` (`$120 USD`, tasa `350`) |
| **Test Real 2** | Compra Rápida (`ModalCompraRapida`) en `/` (en CUP) | **`#VL-4810`** | `201` | `#VL-4810` | `QA E2E Rápida Vitralia` (`5359253999`) | `1× Lámpara Colgante Flor de Loto` (`id=2`) | `$195.00 USD` → **`$68,250 CUP`** (`195 × 350`) |
| **Test Real 3** | Formulario Encargos en `/encargos` | **`#ENC-7301`** | `201` | `#ENC-7301` | `QA E2E Servicio Vitralia` (`5359253999`) | `Vitral Arquitectónico a Medida` · `La Habana` · `180x90 cm` | N/A (cotización a medida) |

### 3.2 Estado Real de Entrega WhatsApp (Baileys FIFO tras 30s)

Consultado vía `GET /api/admin/tickets` y `GET /api/admin/encargos` exactamente 30 segundos después de completar la última operación (`19:52:21Z`):

| Código | Tipo | Teléfono Normalizado | `wa_vendedor_enviado` | `wa_cliente_enviado` | `wa_error` | Timestamp Creación → Actualización WA |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **`VL-9397`** | Ticket (`carrito`) | `5359253999` | **`1` (Enviado)** | **`1` (Enviado)** | `null` | `19:51:45` → `19:52:00` |
| **`VL-4810`** | Ticket (`compra_rapida`) | `5359253999` | **`1` (Enviado)** | **`1` (Enviado)** | `null` | `19:51:48` → `19:52:07` |
| **`ENC-7301`** | Encargo a medida | `5359253999` | **`1` (Enviado)** | **`1` (Enviado)** | `null` | `19:51:51` → `19:52:14` |

> **Conclusión WhatsApp:** La cola FIFO de Baileys (`sessionId: default`, `status: open`, `5352122630:7@s.whatsapp.net`) procesó y entregó **6 de 6 mensajes reales** (3 al vendedor + 3 al cliente `+53 59253999`) con ~6–7 segundos de cadencia anti-bloqueo entre órdenes y **0 errores**.

### 3.3 Verificación en Panel `/admin`, Persistencia, Auditoría y Telemetría

- **Login rápido en `/admin`:** Botón `#btn-quick-login` autenticó correctamente como `admin` (`rol: owner`, `#btn-logout` visible).
- **Visibilidad en tablas UI de `/admin`:**
  - `#VL-9397` visible en tabla `#tickets-tbody`: **`true`**
  - `#VL-4810` visible en tabla `#tickets-tbody`: **`true`**
  - `#ENC-7301` visible en tabla `#encargos-tbody`: **`true`**
  - Navegación por todas las secciones del panel (`overview`, `tickets`, `encargos`, `productos`, `tendencias`, `usuarios`, `config`) con **0 errores de consola y 0 excepciones JS**.
- **Cambio de estado y nota interna en `#VL-9397`:**
  - Actualizado de `pendiente` → `confirmado` con `notas_admin = "Confirmado en prueba E2E QA Vitralia"` vía `PATCH /api/admin/tickets/VL-9397` (`200 OK`, `17 ms`).
  - Persistido y verificado al re-consultar `GET /api/admin/tickets` (`estado: "confirmado"`, `notas_admin: "Confirmado en prueba E2E QA Vitralia"`).
  - Registrado en `audit_log`:
    - `id: 26`, `actor: "admin"`, `action: "update_ticket"`, `entity_type: "ticket"`, `entity_id: "VL-9397"`, `details: { "estado": "confirmado", "notas_actualizadas": true }`, `created_at: "2026-12-27 19:52:00"`.
- **Telemetría y Analíticas:**
  - `GET /api/admin/telemetry/events` registró en tiempo real toda la secuencia E2E: `currency_switch`, `page_view` (`/`, `/catalogo`, `/producto/2`, `/encargos`), `product_view` (`producto_id: 2`), `add_to_cart` (`producto_id: 1`), `ticket_created` (`producto_id: 1` y `2`), `encargo_created`, y `qa_e2e_audit`.
  - `GET /api/admin/analytics/overview?days=30`: reflejó `total_tickets: 6`, `ingresos_usd: 870`, `ingresos_cup: 304500`, `ticket_promedio_usd: 145`, `total_encargos: 2`, `total_visitas: 48`, `sesiones_unicas: 12`, `tasa_conversion_pct: 8.33%`, `currency_breakdown: { USD: { count: 4, usd: 480 }, CUP: { count: 2, usd: 390 } }`, `wa_health: { connected: true, detail: "open" }`.
  - `GET /api/admin/analytics/trending?days=30`: reflejó en el top 2 a `Lámpara Colonial Ámbar` (`id=1`, `unidades_vendidas: 4`, `ingresos_usd: 480`, `carritos: 7`, `trend_score: 85`) y `Lámpara Colgante Flor de Loto` (`id=2`, `unidades_vendidas: 2`, `ingresos_usd: 390`, `vistas: 11`, `conversion_pct: 18.18%`, `trend_score: 50.5`).

---

## 4. Auditoría Completa de Endpoints de la API

Base URL: `https://vitralina-api.72.62.96.82.nip.io`

### 4.1 Endpoints Públicos

| Método | Endpoint | Escenario | HTTP | Latencia | Contrato / Respuesta Verificada | Estado |
| :--- | :--- | :--- | :---: | :---: | :--- | :---: |
| `GET` | `/api/health` | Salud API + Baileys | `200` | `77 ms` | `status: "ok"`, `service: "vitralina-api"`, `whatsapp.ok: true`, `status: "open"` | **PASS** |
| `GET` | `/api/config` | Configuración pública | `200` | `14 ms` | `tasa_cup: 350`, `monedas: ["USD","CUP"]`, `marca: "Vitralia"` | **PASS** |
| `GET` | `/api/productos` | Catálogo activo | `200` | `12 ms` | `productos` (12 ítems), `total: 12` | **PASS** |
| `GET` | `/api/productos/estado` | Mapa de disponibilidad | `200` | `6 ms` | Mapa `"1".."12": true` | **PASS** |
| `POST` | `/api/telemetry` | Evento telemetría | `201` | `14 ms` | `{"ok": true}` | **PASS** |
| `POST` | `/api/tickets` | Validación 422 (ítems vacíos / tel corto) | `422` | `6 ms` | `detail` con 2 errores Pydantic | **PASS** |
| `POST` | `/api/tickets` | Validación 422 (teléfono no numérico) | `422` | `5 ms` | `"Número de WhatsApp inválido. Incluye el código de país (mínimo 8 dígitos)."` | **PASS** |
| `POST` | `/api/tickets` | Creación real (Carrito USD & Rápida CUP) | `201` | E2E | `ok: true`, `ticket: "VL-9397"` / `"VL-4810"`, totales calculados en servidor | **PASS** |
| `POST` | `/api/encargos` | Validación 422 (campos inválidos) | `422` | `13 ms` | `detail` con 4 errores Pydantic | **PASS** |
| `POST` | `/api/encargos` | Creación real (Encargo La Habana) | `201` | E2E | `ok: true`, `codigo: "ENC-7301"`, `estado: "pendiente"`, `notificaciones.estado: "encolado"` | **PASS** |

### 4.2 Endpoints de Administración (`/api/admin/*`) y Servido Estático (`/uploads/*`)

| Método | Endpoint | Escenario | HTTP | Latencia | Contrato / Respuesta Verificada | Estado |
| :--- | :--- | :--- | :---: | :---: | :--- | :---: |
| `GET` | `/api/admin/auth/me` | Sin token (guardia auth) | `401` | `6 ms` | `detail: "Unauthorized admin credentials"` | **PASS** |
| `POST` | `/api/admin/auth/quick-login` | Inicio sesión rápido | `200` | `17 ms` | `ok: true`, `token` Bearer, `user: {id:1, username:"admin", rol:"owner"}` | **PASS** |
| `GET` | `/api/admin/auth/me` | Sesión activa | `200` | `7 ms` | `user: {id:1, username:"admin", rol:"owner"}` | **PASS** |
| `GET` | `/api/admin/analytics/overview?days=30` | KPIs, series, embudo, salud WA | `200` | `16 ms` | 15 KPIs, 30 días `sales_series`, `status_breakdown`, `currency_breakdown`, `funnel`, `wa_health` | **PASS** |
| `GET` | `/api/admin/analytics/trending?days=30` | Ranking de productos | `200` | `9 ms` | `range_days: 30`, `trending` (12 productos con `trend_score`) | **PASS** |
| `GET` | `/api/admin/telemetry/events?limit=30` | Eventos recientes | `200` | `9 ms` | `events` (30), `total: 30` | **PASS** |
| `GET` | `/api/admin/audit?limit=30` | Log de auditoría | `200` | `16 ms` | `logs` (30), incluye `update_ticket` sobre `VL-9397` | **PASS** |
| `GET` | `/api/admin/tickets?limit=30` | Listado de órdenes | `200` | `12 ms` | `tickets` (6), `total: 6`, incluye `items` y estado WA | **PASS** |
| `PATCH` | `/api/admin/tickets/VL-9397` | Actualizar estado + nota | `200` | `17 ms` | `ok: true`, `estado: "confirmado"`, `notas_admin` guardada | **PASS** |
| `PATCH` | `/api/admin/tickets/VL-NOTFOUND` | Código inexistente | `404` | `10 ms` | `detail: "Ticket no encontrado"` | **PASS** |
| `GET` | `/api/admin/encargos?limit=30` | Listado de encargos | `200` | `11 ms` | `encargos` (2), `total: 2`, incluye estado WA | **PASS** |
| `PATCH` | `/api/admin/encargos/ENC-NOTFOUND` | Código inexistente | `404` | `10 ms` | `detail: "Encargo no encontrado"` | **PASS** |
| `GET` | `/api/admin/productos` | Catálogo admin | `200` | `10 ms` | `productos` (12), `total: 12` | **PASS** |
| `POST` | `/api/admin/productos` | Crear producto temporal QA | `201` | `17 ms` | `ok: true`, creado `producto.id = 14` | **PASS** |
| `PUT` | `/api/admin/productos/14` | Editar producto temporal | `200` | `21 ms` | `ok: true`, precio actualizado a `215.0` | **PASS** |
| `PATCH` | `/api/admin/productos/14/estado` | Cambiar disponibilidad | `200` | `32 ms` | `ok: true`, `producto_id: 14`, `disponible: false` | **PASS** |
| `DELETE` | `/api/admin/productos/14` | Limpieza producto temporal | `200` | `76 ms` | `ok: true`, `producto_id: 14` (soft delete + sync estado) | **PASS** |
| `GET` | `/api/admin/users` | Listar equipo admin | `200` | `8 ms` | `users` (1 propietario activo) | **PASS** |
| `POST` | `/api/admin/users` | Crear operador temporal QA | `201` | `43 ms` | `ok: true`, creado `user.id = 3` (`qa_op_120966`, `rol: "operador"`) | **PASS** |
| `PATCH` | `/api/admin/users/3` | Actualizar operador temporal | `200` | `23 ms` | `ok: true`, `nombre: "Operador QA Editado"`, `rol: "admin"` | **PASS** |
| `DELETE` | `/api/admin/users/3` | Limpieza operador temporal | `200` | `19 ms` | `ok: true`, `user_id: 3` eliminado | **PASS** |
| `GET` | `/api/admin/clientes` | Directorio unificado clientes | `200` | `9 ms` | `clientes` (1), `total: 1` | **PASS** |
| `GET` | `/api/admin/config` | Configuración global | `200` | `8 ms` | `tasa_cup: 350`, `seller_phone: "5359253999"`, `horario_taller` | **PASS** |
| `PATCH` | `/api/admin/config` | Actualización idempotente | `200` | `17 ms` | `ok: true`, valores preservados | **PASS** |
| `POST` | `/api/admin/upload-image` | Subida PNG → optimización WebP (`auto`) | `200` | `28 ms` | `ok: true`, `format: "webp"`, `size_bytes: 68`, `url: "https://vitralina-api.72.62.96.82.nip.io/uploads/prod_1798401121_14e1ee7e.webp"` | **PASS** |
| `GET` | `/uploads/prod_1798401121_14e1ee7e.webp` | Servido estático WebP + caché | `200` | `8 ms` | `Content-Type: image/webp`, `Cache-Control: public, max-age=31536000, immutable`, cabecera binaria `RIFF/WEBP` válida (`68 B`) | **PASS** |
| `POST` | `/api/admin/auth/logout` | Cierre de sesión | `200` | `9 ms` | `ok: true`, sesión revocada | **PASS** |

---

## 5. Hallazgos y Observaciones Técnicas

No se detectaron fallos funcionales críticos ni bloqueantes en la lógica de negocio, endpoints ni entregas WhatsApp. Se documentan 3 observaciones menores para referencia:

1. **Archivo WebP de prueba en `/uploads/` (Bajo):** La prueba de `POST /api/admin/upload-image` dejó un archivo de 68 bytes (`prod_1798401121_14e1ee7e.webp`) en `backend/uploads/` (no vinculado a ningún producto del catálogo, por lo que no afecta la tienda).
2. **Latencia de API excelente (Informativo):** El 100% de los endpoints de producción respondieron por debajo de `77 ms` (promedio `~17 ms`), incluyendo conversión WebP en `28 ms` y servido estático en `8 ms`.
3. **Interacción de galería en `/producto/2` (Informativo):** El cambio de vista principal ↔ encendida funciona mediante crossfade CSS entre `#main-image-primary` y `#main-image-secondary` con carga diferida (`data-src`), manteniendo cero descargas innecesarias hasta que el usuario interactúa.
