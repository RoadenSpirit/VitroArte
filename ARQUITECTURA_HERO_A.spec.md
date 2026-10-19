# 📐 Especificación Técnica: Hero Concepto A — «El Taller de Luz Cenital»
**Archivo:** `ARQUITECTURA_HERO_A.spec.md`  
**Estado:** Aprobado para implementación  
**Pila:** Astro SSG + Tailwind CSS + Vanilla JS reactivo de alto rendimiento + Filtros SVG de refracción.

---

## 1. Objetivo y Escena
Construir una puesta en escena inmersiva de 100vh en **modo claro cálido** (`#f7f5f0` a `#fbf9f5`) donde la luz y el cristal sean entes vivos e interactivos:
1. **Lienzo Arquitectónico:** Fondo claro de yeso/lino marfil con textura sutil.
2. **Cáusticas Solares Líquidas:** Malla de refracciones de luz ondulante en tonos ámbar y oro que simulan el paso del sol a través de un vitral emplomado.
3. **Reflector Reactivo (Mouse Spotlight):** El haz lumínico reacciona suavemente a las coordenadas del cursor del usuario (`--mouse-x`, `--mouse-y`) sin bloquear el hilo principal (usando `requestAnimationFrame`).
4. **Interruptor Escénico "Luz de Taller":** Píldora interactiva que permite alternar entre:
   - *Atmósfera Diurna:* Luz natural de galería, refracciones sutiles en lino claro.
   - *Atmósfera Encendida:* El filamento de la pieza central se enciende, proyecta resplandores ambarinos vivos y baña la tipografía con destellos cálidos.
5. **Composición Escénica:**
   - La pieza artística (vitral/lámpara) se coloca en un plano protagónico de alta resolución con profundidad tridimensional.
   - Tipografía editorial de autor con interlineado ceñido y pilares vivos (*El Trazo del Fuego, La Memoria del Cristal, Oficio de Taller*).

---

## 2. Componentes e Impacto
- **Archivo principal:** `src/component/Hero.astro`
- **Sin dependencias pesadas:** Cero librerías 3D de 500KB (Three.js innecesario); implementado con SVG filters nativos (`feTurbulence`, `feColorMatrix`), gradientes radiales acelerados por GPU y matemáticas de lerp suave en Vanilla JS.
- **Rendimiento:** 60fps constantes en móvil y desktop con soporte estricto de `prefers-reduced-motion`.
