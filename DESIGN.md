---
name: VitroArte
description: Taller artesanal de iluminación de autor, cristalería artística y vitrales emplomados en Camagüey.
colors:
  primary: "#ea580c" # orange-600
  primary-hover: "#c2410c" # orange-700
  primary-soft: "#ffedd5" # orange-100
  accent-warm: "#f59e0b" # amber-500
  surface-light: "#f7f7f6"
  surface-card: "#ffffff"
  surface-dark: "#171717" # neutral-900
  text-main: "#111827" # gray-900
  text-muted: "#4b5563" # gray-600
  text-subtle: "#9ca3af" # gray-400
  border-soft: "#e5e7eb" # gray-200
typography:
  display:
    fontFamily: "goodnight, serif, system-ui"
    fontWeight: 800
  body:
    fontFamily: "silver, system-ui, sans-serif"
    fontWeight: 300
rounded:
  sm: "0.5rem"
  md: "0.75rem"
  lg: "1rem"
  xl: "1.5rem"
  full: "9999px"
spacing:
  container: "80rem"
---

# Design System: VitroArte

## Overview
VitroArte evoca la nobleza del trabajo en vidrio templado, cristal texturizado, cañuelas de plomo y forja tradicional colonial. La estética es sobria, cálida y de alta gama, evitando artificios digitales innecesarios y priorizando la fotografía auténtica de las obras y su interacción con la luz.

## Colors
- **Tono Principal (Ámbar / Naranja Cobre):** Inspirado en el resplandor de la luz a través del cristal texturizado (`#ea580c`).
- **Superficie Lienzo:** Fondo cálido claro (`#f7f7f6`) que otorga descanso visual y realza los contrastes de los vitrales.
- **Superficie Oscura:** Fondo nocturno y sobrio (`#171717`) para cabeceras y pie de página, recreando la atmósfera de las luminarias encendidas.
- **Neutros y Textos:** Escala tipográfica en grises minerales (`#111827` para titulares y `#4b5563` para prosa).

## Typography
- **Display & Titulares:** Tipografía de autor `Goodnight London Sans` para dotar de carácter artesanal a nombres de piezas y lemas.
- **Cuerpo y Lectura:** Tipografía `Silver Buttercup` y fuentes sans-serif legibles con amplio interlineado para especificaciones y descripciones técnicas.

## Layout & Composition
- **Enfoque Editorial:** Composiciones asimétricas con proporciones generosas, espacios en blanco respirables y balance entre imágenes verticales/horizontales.
- **Catálogo Funcional:** Grid responsivo (1 a 3 columnas) con tarjetas de producto bien delimitadas y sin saturación.

## Elevation & Depth
- Sombras contenidas y naturales (`shadow-sm`, `shadow-md`, `shadow-lg` discretos con bordes sutiles `border-gray-200/80`).
- Se evitan sombras hipertrofiadas (`shadow-2xl`) y alturas fijas forzadas que distorsionan las proporciones del cristal.

## Shapes & Masonry (Pinterest Grid)
- Formato responsivo estilo Pinterest con `columns-1 sm:columns-2 lg:columns-3` y `break-inside-avoid`.
- Adaptación de proporciones orgánicas (`aspect-[3/4]`, `aspect-[4/5]`, `aspect-[1/1]`, `aspect-[4/3]`) respetando la geometría natural de las lámparas colgantes, de mesa y vitrales.
- Hover suave y contenido (`scale-105`) con desvanecimiento cruzado únicamente cuando existe imagen secundaria real.

## Components
- **Barra de Navegación:** Sticky superior con efecto traslúcido (`backdrop-blur-md`), selector dinámico de moneda y acceso directo al Drawer de compra.
- **Tarjeta de Catálogo (`Card`):** Visor con hover sutil entre foto principal y foto secundaria/detalle, indicador de "Pieza Única" o "Bajo Encargo" y precio claro.
- **Drawer de Compra (`CartDrawer`):** Panel deslizable que agrupa los ítems elegidos, calcula subtotales en la moneda activa y genera tickets de compra oficiales para WhatsApp.

## Do's and Don'ts
- **DO:** Usar fotografías reales de obras y vitrales del taller.
- **DO:** Mantener los datos técnicos claros (técnica, dimensiones, precio en USD de referencia).
- **DON'T:** No usar GIFs de stock, iconos de fantasía o animaciones estridentes.
- **DON'T:** No usar gradientes multicolores chillones o texto con `gradient-text` difícil de leer.
