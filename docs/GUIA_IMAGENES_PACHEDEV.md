# Guía de imágenes Pachedev

Esta guía define cómo analizar y solicitar nuevas imágenes para el sitio. Antes
de generar, se debe elegir el propósito de la página y comparar contra los
assets de referencia; no se parte de un estilo genérico.

## Referencias visuales locales

| Asset | Uso | Patrones que se conservan |
| --- | --- | --- |
| `addons/pdev_website/static/src/img/home_hero.webp` | Inicio | Dispositivos y producto digital sobre fondo claro, interfaz navy, tarjetas flotantes, líneas de conexión y sombra suave. |
| `addons/pdev_website/static/src/img/about_hero.png` | Sobre mí | Composición editorial de varias capas: pantalla principal, datos visuales y tarjetas informativas sobre blanco. |
| `addons/pdev_website/static/src/img/cookie_policy_hero.png` | Cookies | Ilustración 3D focal para una acción de confianza; no usa interfaces ni dispositivos de Odoo. |
| Portada del artículo de bienvenida (adjunto de Website) | Blog | Diagrama tecnológico de marca: nodos, servicios y jerarquía visual clara junto al título editorial. |

Los recursos de terceros de `muk_*` no son referencias de la identidad del
sitio.

## ADN visual de Pachedev

- Fondo muy claro (`#F9FAFE` o blanco) y amplio espacio negativo.
- Azul marino `#172B4D` como color dominante; azul secundario `#1E49BE` para
  conectores, bordes y acentos. El degradado azul-violeta se reserva para una
  señal focal, no para cubrir toda la imagen.
- Superficies blancas, esquinas moderadamente redondeadas y sombras suaves,
  nunca efectos pesados o fondos oscuros completos para un hero normal.
- Lenguaje de ingeniería: interfaces abstractas, diagramas, nodos, tarjetas,
  flujos, seguridad, automatización y dispositivos cuando el propósito lo
  justifica.
- La imagen es una pieza de apoyo del contenido: debe dejar aire y no competir
  con el H1, subtítulo y CTA del sitio.

## Estructura según propósito

| Propósito de página | Motivo visual | Composición recomendada | Texto dentro de imagen |
| --- | --- | --- | --- |
| Inicio / servicios | Capacidades, plataformas o resultados | Pantalla o sistema central con tarjetas y conectores; espacio para la copia exterior. | Evitarlo. Los beneficios deben ir en HTML. |
| Sobre mí / portafolio | Trayectoria, proceso o caso de éxito | Capas editoriales y visualización de sistema; una narrativa secundaria a la página. | Solo si es esencial y previamente aprobado. |
| Blog | Tema del artículo | Diagrama editorial o una ilustración focal ligada al tema; el título queda siempre en HTML. | Preferentemente no. |
| Privacidad, cookies o legal | Confianza, control y protección | Ilustración limpia: escudo, permisos, controles o flujo de consentimiento. | No; no usar mockups genéricos de Odoo. |
| Contacto / conversión | Cercanía profesional y colaboración | Escena tecnológica sobria o abstracción de comunicación; mantener espacio negativo para formulario/CTA. | No. |

## Política de texto y marcas

1. Por defecto, generar **sin texto**, números, logotipos de terceros ni
   capturas de interfaces reales. Los modelos generativos degradan letras y
   marcas; la página ya aporta la tipografía Inter y el contenido accesible.
2. Solo se permite texto si el requerimiento lo declara explícitamente y se
   aporta el texto exacto, idioma, posición y un plan de revisión visual. Si
   falla, se elimina de la imagen y se implementa como HTML/CSS.
3. El logotipo Pachedev no se genera ni se redibuja dentro de una imagen. Se
   usa el asset oficial del sitio cuando haga falta.
4. Una imagen no debe afirmar métricas, certificaciones, marcas o clientes que
   no estén verificadas en el contenido de la página.

## Flujo obligatorio antes de generar

1. Identificar ruta, audiencia, intención y ubicación: hero, portada de blog,
   tarjeta, sección o fondo.
2. Revisar los assets de referencia anteriores y elegir uno o dos patrones
   aplicables; indicar cuáles en el prompt.
3. Definir la composición respecto a la copia HTML: por ejemplo, sujeto a la
   derecha si el texto está a la izquierda. Especificar relación de aspecto y
   si requiere transparencia.
4. Determinar si necesita texto. La respuesta esperada es «no» salvo una razón
   editorial concreta.
5. Generar localmente, inspeccionar a tamaño real dentro de la página y revisar
   contraste, recorte responsive, carga y coherencia con la paleta.
6. Guardar como asset versionado con nombre semántico en
   `addons/pdev_website/static/src/img/`; no sustituir una imagen existente sin
   una solicitud explícita. Actualizar su referencia y documentar el propósito.

## Plantilla de prompt

```text
Use case: <categoría de imagen>
Asset type: <hero / portada de blog / tarjeta / sección>
Page purpose: <qué debe comunicar la ruta>
Visual references: Pachedev <home_hero.webp / about_hero.png / cookie_policy_hero.png>;
preserve <patrones concretos>
Primary subject: <objeto o concepto>
Composition: <relación de aspecto, ubicación del sujeto y espacio negativo para HTML>
Style: editorial tecnológico Pachedev; fondo claro, navy #172B4D, azul #1E49BE,
tarjetas blancas, líneas de conexión discretas y sombras suaves
Text: none | "<texto exacto>"
Constraints: <transparencia, accesibilidad, recorte móvil>
Avoid: mockups de Odoo, texto ilegible, logos de terceros, marcas inventadas,
watermarks, fondos recargados o estilo ajeno a Pachedev
```

## Criterios de aceptación

- Cumple un objetivo reconocible de la página incluso sin texto incrustado.
- Mantiene suficiente contraste y aire cuando se coloca junto al contenido.
- Se reconoce como parte de Pachedev por paleta, profundidad y composición,
  no por copiar un asset anterior.
- No contiene letras defectuosas, marcas no autorizadas ni una interfaz falsa
  que pueda confundirse con una captura del producto.
- Es responsive y su punto focal sobrevive al recorte móvil.
