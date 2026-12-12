#set page(paper: "us-letter", margin: (x: 0.75in, y: 0.66in), numbering: "1")
#set text(font: ("Segoe UI", "Helvetica Neue", "Arial", "Liberation Sans", "DejaVu Sans"), size: 11pt, fill: rgb("#213a48"))
#set par(leading: 0.62em)
#show heading: set text(fill: rgb("#142e43"))

#let brand = rgb("#14796d")
#let eyebrow(t) = text(fill: brand, weight: "bold", size: 10pt, t)
#let panel(t) = block(width: 100%, fill: rgb("#edf5f1"), inset: 13pt, radius: 5pt, t)
#let metric(label, amount, caption) = panel[
  #eyebrow(label)
  #v(3pt)
  #text(size: 17pt, weight: "bold", amount)
  #linebreak()
  #text(size: 9pt, caption)
]

#eyebrow[AI ASSESSMENTS / GUÍA DE PRÁCTICA]
= Descubrimiento
== Decisión
#text("La cita acredita lo que se dijo. El cotejo humano determina qué dato sostiene. Usa la consulta para medir.")

== Evidencia del caso
#text("Hay 14,006 eventos, 14,005 intervenciones únicas y 14,004 órdenes elegibles. La estimación fue 16,764. En el portal, separa el gasto compartido de la resolución atribuible a cada cohorte.")

#panel[Los datos y las decisiones de Briarwell son ficticios.]

#pagebreak()
== Repite el método
#text("Compara fechas UTC, clave de orden, evento duplicado, cierre y atribución. Pide a quien custodia el contrato que señale qué se dejaría de comprar.")

== Revisión entre pares
1. Abre la plantilla correspondiente y define la unidad de trabajo.
2. Enlaza una fuente y describe qué observación alteraría el pedido.
3. Lee en voz alta quién decide, cuándo lo hace y qué falta.

== Antes de cerrar
Anota la fecha de corte y comprueba que artefacto, guion y decisión usan la misma versión.
