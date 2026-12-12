"""Material del alumno y sumarios de dos páginas desde los resultados del curso."""
from __future__ import annotations

from pathlib import Path

from assessment_toolkit.books import table, save, workbook
from assessment_toolkit.io import ART, ROOT, read_json, write_json, write_text
from assessment_toolkit.report import PAGE, PALETTE, literal

OUT = ROOT / "downloads"
EXERCISE = OUT / "ejercicio"
KEY = OUT / "claves"


def sections():
    d2 = read_json(ART / "D2/discovery.json")
    d3 = read_json(ART / "D3/priorities.json")
    d4 = read_json(ART / "D4/readiness.json")
    d5 = read_json(ART / "D5/poc-results.json")
    d6 = read_json(ART / "D6/model.json")
    d7 = read_json(ART / "D7/sensitivity.json")
    d8 = read_json(ART / "D8/decision.json")
    level = d4["assets"][0]
    claims = d8["claims"]
    low = d7["scenarios"]["Low"]
    first = d5["controls"][0]
    return [
        ("Mandato y sesiones", "01-mandato.md",
         "Pide una decisión concreta y quién puede firmarla. Sal de cada sesión con un compromiso verificable.",
         "S1 parte de la última orden. Aparecen la búsqueda de procedimiento y la recaptura de certificados; "
         "el piloto de garantía ya tiene dueño. Invita a Imani para verificar claves y permisos.",
         "Reconstruye alta, servicio y certificación. Pausa antes de sugerir tecnología y decide cuál será tu siguiente pregunta."),
        ("Descubrimiento", "02-descubrimiento.md",
         "La cita acredita lo que se dijo. El cotejo humano determina qué dato sostiene. Usa la consulta para medir.",
         f"Hay {d2['qualifying_events']:,} eventos, {d2['interventions']:,} intervenciones únicas y "
         f"{d2['eligible_orders']:,} órdenes elegibles. La estimación fue {d2['interview_estimate']:,}. "
         "En el portal, separa el gasto compartido de la resolución atribuible a cada cohorte.",
         "Compara fechas UTC, clave de orden, evento duplicado, cierre y atribución. "
         "Pide a quien custodia el contrato que señale qué se dejaría de comprar."),
        ("Priorización", "03-priorizacion.md",
         "Conserva los votos y el desempate. Registra el alcance que puede avanzar por separado.",
         f"Documentos y campo suman {d3['priorities'][0]['score']} puntos. El respaldo documental desempata. "
         f"Garantía registra {d3['warranty']['invalid_items']} ítems inválidos y vuelve al circuito de reglas.",
         "Cambia solo la necesidad de escoger pasos. Verifica que el permiso, puntuación y caja se mantienen."),
        ("Preparación", "04-preparacion.md",
         "Califica evidencia por dimensión. Pide por separado la autorización para leer, escribir u operar.",
         "La segunda familia de la cola East tiene " + "/".join(map(str, level["levels"])) +
         " y conserva la lectura denegada. La primera familia tiene permiso acotado a la muestra.",
         "Registra hecho, fuente y observación que movería un nivel. Asigna al ensayo de revocación un dueño y fecha."),
        ("Arquitectura y prueba", "05-arquitectura-y-prueba.md",
         "Comprueba derechos antes de recuperar. Firma alcance y tope de prueba hoy y juzga las mediciones al cierre.",
         f"Con permiso hay {d5['traces']['permitted']['retrievals']} recuperación; tras revocar hay "
         f"{d5['traces']['revoked']['retrievals']}. El control de frontera ejecutó "
         f"{first['first_complete']}/{first['documents']} completos, {first['critical_escapes']} escapes "
         f"y {first['median_reduction']:.0%} de reducción mediana.",
         "Empareja cada documento en ambos modos. Cuenta corrección humana y registra por qué se retiene o libera."),
        ("Economía", "06-modelo.md",
         "Convierte a caja las horas que dejan de comprarse. Mete cada desembolso y permiso en su mes.",
         f"Plan cruza de US${d6['month_25_cumulative']:,.2f} a US${d6['month_26_cumulative']:,.2f}. "
         f"Low tiene VAN de US${low['npv_usd']:,.2f} y recupera en {low['payback_months']:.2f} meses.",
         "Reconcilia los meses 0–36, el precio de la inferencia, los topes y los dos criterios de Finanzas. "
         "La TIR y el ROI dan contexto; el VAN y el plazo gobiernan el pedido."),
        ("Entrega y operación", "07-entrega.md",
         "Presenta el pedido en la lámina 2. Distingue conformidad técnica, autorización de gasto y aceptación de resultados.",
         f"Se ratificó el tope documental de US{claims[0]['screen']}. Un cambio en el permiso de campo "
         "obliga a regenerar el informe, las notas y la recomendación.",
         "Practica la alarma y comprueba que la siguiente orden llega al supervisor después de revertir. "
         "Registra quién autoriza reabrir y qué prueba pedirá."),
    ]


def summary(title, decision, example, practice):
    return "\n".join([
        PAGE, PALETTE, "#eyebrow[AI ASSESSMENTS / GUÍA DE PRÁCTICA]", f"= {title}",
        "== Decisión", literal(decision), "", "== Evidencia del caso", literal(example), "",
        "#panel[Los datos y las decisiones de Briarwell son ficticios.]", "",
        "#pagebreak()", "== Repite el método", literal(practice), "",
        "== Revisión entre pares",
        "1. Abre la plantilla correspondiente y define la unidad de trabajo.",
        "2. Enlaza una fuente y describe qué observación alteraría el pedido.",
        "3. Lee en voz alta quién decide, cuándo lo hace y qué falta.", "",
        "== Antes de cerrar", "Anota la fecha de corte y comprueba que artefacto, guion y decisión usan la misma versión.", "",
    ])


def exercise():
    write_text(EXERCISE / "00-CONSIGNA.md", """# Ejercicio final

Abre el anexo firmado y el libro de trabajo. Decide qué caja puedes reconocer y qué autorización pedirías. Conserva el horizonte y el criterio del escenario bajo del caso.

Entrega una recomendación de una página, una celda recalculada con su fuente, una pregunta a quien puede resolver la incertidumbre principal y un compromiso con dueño y fecha. Usa el formato de entrega y conserva tus supuestos.
""")
    write_text(EXERCISE / "01-ANEXO.md", """# Anexo firmado · 2026-12-11

Celia Orwick, Finanzas. Reconozco el 41 % de las horas netas documentales como potencialmente evitables. Falta identificar el turno o renglón que se retiraría.

Imani Celwick, TI. Una familia de manuales conserva el acceso pendiente. No hay fecha confirmada para habilitar el alcance de campo.

El permiso anterior cubre la muestra documental de 120 documentos para trabajo en paralelo. La ratificación escrita de Nora sigue acotada a la prueba de seis semanas. Aplica la evidencia del anexo al escenario solicitado.
""")
    write_text(EXERCISE / "02-ENTREGA.md", (ROOT / "templates/07-entrega.md").read_text(encoding="utf-8"))
    write_text(EXERCISE / "03-FUENTES.md", """# Fuentes del encargo

- Ventana operativa del 1 de noviembre de 2025 inclusive al 1 de noviembre de 2026 exclusivo, en UTC.
- Archivos de contexto en cases/briarwell/finance y resultados de descubrimiento en artifacts/D2.
- Criterio de Finanzas. VAN en USD nominales mayor o igual a cero y recuperación simple de hasta 30 meses en escenario bajo, horizonte de 36 meses.
- El permiso de muestra figura en cases/briarwell/poc/contract.json.
""")
    book = workbook()
    table(book, "Consigna", ["Campo", "Entrada del participante"], [
        ["Mes inicial documentado", None], ["Mes de permiso de campo", None],
        ["Horas marginales reconocidas", None], ["Tipo y cobertura", None],
        ["Acción y autoridad", None],
    ])
    table(book, "Flujos", ["Mes", "Cobertura documental", "Fracción evitable documental", "Caja documental",
                           "Cobertura de campo", "Caja de campo", "Costos", "Saldo acumulado", "Procedencia"], [
        [month, *[None] * 8] for month in range(37)
    ])
    table(book, "Decisión", ["Métrica", "Celda o cálculo", "Fuente"], [
        ["VAN de escenario bajo", None, None], ["Recuperación", None, None],
        ["Evidencia requerida", None, None], ["Autorización solicitada", None, None],
    ])
    save(book, EXERCISE / "modelo-sin-resolver.xlsx")
    from dataclasses import replace
    from assessment_toolkit.finance import DOCS, FIELD, data, metrics, project
    model = data(read_json(ART / "D2/discovery.json"))
    candidates = tuple(replace(case, share=.41) if case.key == DOCS else
                       replace(case, permission_month=None, cash_month=None) if case.key == FIELD else case
                       for case in model["cases"])
    answer = metrics(model, project(model, model["scenarios"]["Low"], candidates)[0])
    write_json(KEY / "resultado-ejercicio.json", answer)
    write_text(KEY / "rubrica.md", f"""# Pauta reservada · ejercicio final

Con el 41 % y campo sin fecha confirmada, el VAN de bajo es US${answer['npv_usd']:,.2f}. Si no hay cruce, consigna «sin cruce en 36 meses». Usa cero de caja e inferencia de campo mientras falte permiso y distingue horas potencialmente evitables de un pago contratado que pueda retirarse.

- **Decisión**. Distingue POC y programa. Comprueba el permiso y tope de la prueba.
- **Cálculo**. Acredita origen del 41 %, cobertura por mes y exclusión de campo. Conserva el descuento y criterio de bajo.
- **Pregunta**. Pide prueba contractual o de derechos que realmente cambiaría el resultado.
- **Compromiso**. Identifica receptor, fecha y prueba verificable.

Acepta un recorte documental autorizado o una decisión de esperar fundada en el cálculo y la evidencia.
""")


def main():
    for index, (title, template, decision, example, practice) in enumerate(sections(), 1):
        folder = OUT / f"seccion-{index}"
        kit = (ROOT / "templates" / template).read_text(encoding="utf-8")
        appendix = ""
        if index == 4:
            evidence = read_json(ART / "D4/readiness.json")
            labels = ("Datos", "Integración", "Gobierno", "Organización")
            explanations = [
                ("La conciliación de serie y vigencia se hace cada turno.", "Un formato nuevo sin rastro bajaría a 3."),
                ("La copia de lectura concilia por clave de cola y registro de revisión.", "Sin verificar el vínculo bajaría a 3."),
                ("Hay responsables y vencimientos registrados.", "Demostrar la revocación de una copia vencida subiría a 4."),
                ("Existe dueña de cola y suplencia diurna programada.", "Un turno sin asignación bajaría a 3."),
            ]
            appendix = "\n## Ejemplo de la cola documental\n\n" + "\n".join(
                f"- **{label} · {level}/4**. {fact} Expediente {obs[1]}. {change}"
                for label, level, obs, (fact, change) in zip(labels, evidence["assets"][0]["levels"],
                                                           evidence["assets"][0]["observations"], explanations)
            ) + "\n"
        write_text(folder / "kit.md", f"# Kit {index} · {title}\n\n{decision}\n\n"
                   f"[Plantilla original](../../templates/{template})\n\n{kit}{appendix}\n")
        write_text(folder / "sumario.typ", summary(title, decision, example, practice))
    exercise()
    print("Siete kits, siete sumarios editables y carpeta del alumno generados.")


if __name__ == "__main__":
    main()
