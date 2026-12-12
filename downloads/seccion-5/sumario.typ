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
= Arquitectura y prueba
== Decisión
#text("Comprueba derechos antes de recuperar. Firma alcance y tope de prueba hoy y juzga las mediciones al cierre.")

== Evidencia del caso
#text("Con permiso hay 1 recuperación; tras revocar hay 0. El control de frontera ejecutó 105/120 completos, 0 escapes y 54% de reducción mediana.")

#panel[Los datos y las decisiones de Briarwell son ficticios.]

#pagebreak()
== Repite el método
#text("Empareja cada documento en ambos modos. Cuenta corrección humana y registra por qué se retiene o libera.")

== Revisión entre pares
1. Abre la plantilla correspondiente y define la unidad de trabajo.
2. Enlaza una fuente y describe qué observación alteraría el pedido.
3. Lee en voz alta quién decide, cuándo lo hace y qué falta.

== Antes de cerrar
Anota la fecha de corte y comprueba que artefacto, guion y decisión usan la misma versión.
