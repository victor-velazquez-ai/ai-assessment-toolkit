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
= Economía
== Decisión
#text("Convierte a caja las horas que dejan de comprarse. Mete cada desembolso y permiso en su mes.")

== Evidencia del caso
#text("Plan cruza de US$-1,956.67 a US$7,439.72. Low tiene VAN de US$-26,093.45 y recupera en 35.64 meses.")

#panel[Los datos y las decisiones de Briarwell son ficticios.]

#pagebreak()
== Repite el método
#text("Reconcilia los meses 0–36, el precio de la inferencia, los topes y los dos criterios de Finanzas. La TIR y el ROI dan contexto; el VAN y el plazo gobiernan el pedido.")

== Revisión entre pares
1. Abre la plantilla correspondiente y define la unidad de trabajo.
2. Enlaza una fuente y describe qué observación alteraría el pedido.
3. Lee en voz alta quién decide, cuándo lo hace y qué falta.

== Antes de cerrar
Anota la fecha de corte y comprueba que artefacto, guion y decisión usan la misma versión.
