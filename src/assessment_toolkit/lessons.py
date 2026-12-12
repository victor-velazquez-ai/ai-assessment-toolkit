"""Vistas de las dieciséis lecciones con valores de voz y de pantalla."""
from .io import ART, CASE, read_json, write_json, write_text

LESSONS = {
    "asm-1-1": ("D6", "El trabajo de quien lidera un assessment", (), ()),
    "asm-1-2": ("D8", "Cinco sesiones con una decisión por sesión", (), ()),
    "asm-2-1": ("D1", "La última excepción que de verdad ocurrió", ("transcripción ficticia",), ()),
    "asm-2-2": ("D1", "De conversación a catálogo con evidencia",
                ("transcripción ficticia", "Claude Code, suscripción", "reproducción guardada",
                 "revisión del equipo del curso", "control didáctico"), ()),
    "asm-2-3": ("D2", "Medir el volumen en los datos operativos", ("simulación",), ()),
    "asm-3-1": ("D3", "Priorizar el problema y conservar el desacuerdo", ("simulación",), ("D3",)),
    "asm-3-2": ("D3", "Elegir reglas, IA asistiva o un agente", ("simulación",), ("D3",)),
    "asm-4-1": ("D4", "La preparación se demuestra con evidencia", ("simulación",), ("D4", "Typst")),
    "asm-4-2": ("D4", "Convertir brechas en acciones con dueño", ("simulación",), ("D4",)),
    "asm-5-1": ("D5", "Diseñar para el trabajo y sus límites", ("arquitectura propuesta", "simulación"), ("Typst",)),
    "asm-5-2": ("D5", "Firmar la prueba más pequeña que decide algo", ("simulación", "control didáctico"), ()),
    "asm-6-1": ("D6", "Reconstruir el costo de hoy", ("simulación", "supuesto"), ("D6",)),
    "asm-6-2": ("D6", "Modelar el retorno a tres años", ("simulación", "supuesto de descuento"), ("D6",)),
    "asm-6-3": ("D7", "Llevar el escenario bajo a la decisión", ("simulación",), ("D7",)),
    "asm-7-1": ("D8", "Entregar un informe que pide una decisión", ("simulación",), ("D8", "Typst")),
    "asm-7-2": ("D8", "Cerrar la sala y dirigir el paso a producción", ("simulación",), ("D8",)),
}

SCREENS = {
    "asm-3-1": {"prioridades-recalculated.xlsx": "Votos, decisión y prioridad ordenada"},
    "asm-3-2": {"prioridades-recalculated.xlsx": "Reglas, puntuación y traza de intentos"},
    "asm-4-1": {"mapa.png": "Madurez por dimensión y permiso separado"},
    "asm-5-1": {"arquitectura.png": "Orden, permiso previo y derivación al supervisor"},
    "asm-6-2": {"plan-cash.png": "Cruce del acumulado entre meses 25 y 26"},
    "asm-6-3": {"scenario-cash.png": "Curvas Plan, Low y Stress"},
    "asm-7-1": {"pagina-1.png": "Pedido y alcance", "pagina-2.png": "Cola, madurez y autorización",
                "pagina-3.png": "Economía y sensibilidad", "pagina-4.png": "Compromisos y fuentes", "laminas/Slide2.PNG": "Pedido ejecutivo",
                "month25/pagina-3.png": "Economía con permiso de campo en mes 25",
                "month25/laminas/Slide7.PNG": "VAN plan actualizado",
                "informe.pdf": "Informe ejecutivo de cuatro páginas", "decision.pdf": "Presentación exportada desde PowerPoint"},
    "asm-7-2": {"laminas/Slide9.PNG": "Compromisos para el siguiente comité", "laminas/Slide10.PNG": "Conformidad, ratificación y traspaso"},
}


def value(label, exact, unit="", places=0):
    voice = round(exact, places) if isinstance(exact, (int, float)) and not isinstance(exact, bool) else exact
    return {"label": label, "exact": exact, "voice": voice, "unit": unit}


def opportunity_view(output):
    source = read_json(CASE / "operations.json")["sources"]["portal_contract"]
    transcript = CASE / "transcripts/02-01.txt"
    text = transcript.read_text(encoding="utf-8")
    write_text(output / "transcript.txt", text)
    quote = next(line for line in text.splitlines() if "Keep it off the savings line" in line)
    start = text.index(quote)
    row = {
        "id": "order_status", "source": "transcripts/02-01.txt",
        "quote": quote, "start": start, "end": start + len(quote),
        "owner": source["owner"], "shared_commitment": source["invoice"],
        "portal_allocated_usd": source["portal_allocated_usd"], "cash_usd": source["portal_cash_usd"],
        "next_evidence": "Channel schedule from the contract custodian, with removable hours.",
        "label": "comprobación automática",
    }
    write_json(output / "last-exception.json", row)
    print("WO-FINCH · una segunda consulta durante el ciclo de calor")
    print("Portal y mesa comparten gasto · caja US$0 · pedir el anexo marginal por canal")
    return [value("orden", "WO-FINCH"), value("caja del portal", row["cash_usd"], "USD"),
            value("evidencia pendiente", row["next_evidence"])]


def lesson(ident, output):
    from .demos import d1, d2, d3, d6, d7
    provider = {}
    if ident == "asm-2-1":
        values = opportunity_view(output)
    elif ident == "asm-2-2":
        response = d1.run("review", output)
        catalog = read_json(output / "reviewed-catalog.json")
        correction = next(row for row in catalog["rows"] if row["review"]["disposition"] == "correct")
        print(f"Cotejo de {correction['candidate_id']} · {correction['review']['reason']}")
        print(f"Antes: {correction['proposed_open_issue']}\nDespués: {correction['open_issue']}")
        values = [
            value("propuestas", response["candidates"]), value("disposiciones", response["reviews"]),
            value("correcciones", sum(row["review"]["disposition"] == "correct" for row in catalog["rows"])),
            value("tiempo de campo como estimación", correction["value"], "minutos por orden", 2),
        ]
        provider = {key: response[key] for key in ("provider", "model_id", "cache_hit", "request_hash")}
    elif ident == "asm-2-3":
        result = d2.run(output, ident)
        values = [value(label, result[key], "órdenes" if key.endswith("_orders") or key == "interview_estimate" else "")
                  for key, label in [("closed_orders", "cerradas"), ("qualifying_events", "eventos"),
                   ("interventions", "intervenciones únicas"), ("eligible_orders", "elegibles"),
                   ("conditionally_covered_orders", "alcance potencial"), ("interview_estimate", "estimación")]]
    elif ident.startswith("asm-3"):
        result = d3.run(output, view=ident, books=False)
        if ident == "asm-3-1":
            values = [value(row["case_id"], row["score"], "puntos de 24") for row in result["priorities"]]
        else:
            warranty = result["warranty"]
            values = [value(key, warranty[key]) for key in (
                "invalid_items", "unique_items", "affected_batches", "received_batches")]
            values.extend(value("ruta", row["route"]) for row in result["routing_control"])
    elif ident.startswith("asm-4"):
        from .demos import d4
        result = d4.run(output, view=ident, books=False)
        values = [value("madurez de la cola", " / ".join(map(str, result["assets"][0]["levels"]))),
                  value("permiso de lectura para segunda familia", result["assets"][0]["actions"]["shadow"]),
                  value("permiso de la muestra", result["assets"][1]["actions"]["shadow"]),
                  value("acciones con dueño", len(result["inventory"]))]
    elif ident.startswith("asm-5"):
        from .demos import d5
        result = d5.run(output, view=ident)
        if ident == "asm-5-1":
            values = [value("recuperaciones con permiso", result["traces"]["permitted"]["retrievals"]),
                      value("recuperaciones sin permiso", result["traces"]["revoked"]["retrievals"]),
                      value("destino de la derivación", result["traces"]["revoked"]["destination"])]
        else:
            values = [value("completos en frontera", result["controls"][0]["first_complete"]),
                      value("completos en control de primera salida", result["controls"][1]["first_complete"]),
                      value("escapes en control de liberación", result["controls"][2]["critical_escapes"]),
                      value("mediana en frontera", result["controls"][0]["median_reduction"] * 100, "%", 0),
                      value("mediana en control de tiempo", result["controls"][3]["median_reduction"] * 100, "%", 1)]
    elif ident == "asm-6-3":
        result = d7.run(output, books=False)
        values = [value(f"VAN {label}", row["npv_usd"], "USD")
                  for label, row in result["scenarios"].items()]
        values += [value("recuperación de bajo", result["scenarios"]["Low"]["payback_months"], "meses", 1),
                   value("efecto aislado de adopción", result["impacts"][2]["npv_delta_usd"], "USD")]
    elif ident in ("asm-1-1", "asm-6-1", "asm-6-2"):
        result = d6.run(output, view=ident, books=False)
        if ident == "asm-1-1":
            gov = read_json(CASE / "decision-governance.json")
            write_json(output / "mandate.json", {"ticket": gov["ticket"], "sponsor": gov["ticket_owner"],
                                                "session": gov["sessions"][0]})
            values = [value(key, result["teaching_example"][key], unit) for key, unit in [
                ("monthly_hours", "h/mes"), ("rate", "USD/h"), ("monthly_value", "USD/mes"), ("annual_value", "USD/año")
            ]]
        elif ident == "asm-6-1":
            values = [value(key, result["baseline"][key], "USD") for key in (
                "field_total", "field_addressable", "document_addressable", "portal_cash")]
            values += [value(row["cohort"], row["rate"] * 100, "%", 1) for row in result["portal"]]
        else:
            values = [value("saldo mes 25", result["month_25_cumulative"], "USD"),
                      value("saldo mes 26", result["month_26_cumulative"], "USD"),
                      value("recuperación simple", result["financials"]["payback_months"], "meses", 1),
                      value("VAN plan", result["financials"]["npv_usd"], "USD"),
                      value("tope de prueba", result["poc"]["spending_cap"], "USD", 2)]
    elif ident == "asm-1-2":
        gov = read_json(CASE / "decision-governance.json")
        session = gov["sessions"][0]
        write_json(output / "agenda.json", gov["sessions"])
        write_json(output / "s1-card.json", session)
        print(f"{len(gov['sessions'])} sesiones · {session['question']}")
        print(session["fallback"])
        values = [value("sesiones", len(gov["sessions"])), value("invitar a S2", "Imani Celwick"),
                  value("primer circuito de reglas observado", "Warranty intake")]
    else:
        result = read_json(ART / "D8/decision.json")
        changed = read_json(ART / "D8/month25/decision.json")
        if ident == "asm-7-2":
            for record in result["governance"]["records"]:
                print(f"{record['version']} · {record['date']} · {record['status']}")
            path = ART / "D8/handoff.json"
            traces = read_json(path) if path.is_file() else {}
            write_json(output / "decision-sequence.json", result["governance"]["records"])
            if traces:
                print("simulación · alarma de permiso · reversión · siguiente orden en manual")
            values = [value("acta técnica", result["governance"]["records"][0]["date"]),
                      value("ratificación", result["governance"]["records"][1]["date"]),
                      value("tope autorizado", result["claims"][0]["value"], "USD", 2),
                      value("recuperaciones tras reversión", traces.get("next_order", {}).get("retrievals"))]
        else:
            write_json(output / "decision-change.json", {
                "plan_npv_baseline": result["claims"][1], "plan_npv_month25": changed["claims"][1],
                "decision": changed["decision"],
            })
            print(f"VAN plan · {result['claims'][1]['screen']} → {changed['claims'][1]['screen']}")
            values = [value("VAN plan", result["claims"][1]["value"], "USD"),
                      value("VAN mes 25", changed["claims"][1]["value"], "USD"),
                      value("VAN bajo", result["claims"][2]["value"], "USD"),
                      value("tope documental", result["claims"][0]["value"], "USD", 2),
                      value("rampa inicial de campo", 54, "%")]
    from .resources import peak_rss_mib
    write_json(output / "lesson-values.json", {"values": values, "peak_rss_mib": peak_rss_mib(), **provider})

