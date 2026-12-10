"""Revisa un día antes de publicarlo: formato y REGLAS DURAS (las lecciones que ya han costado dinero).

Uso:  python3 revisar.py data/dias/AAAA-MM-DD.json
Termina con "REVISION_OK" (código 0) o con la lista de errores y "REVISION_FALLA" (código 1).
Si falla, NO se publica: se cambia el pick (otra línea u otro mercado del mismo partido) o se quita, y se vuelve a pasar.
Las reglas están explicadas en aprendizaje.md (sección "Reglas duras") y en sonadoras.md.
"""
import json
import re
import sys

CUOTA_MIN = 1.25       # decisión del usuario (10/12/2026): por debajo se acierta igual, pero no paga
PROB_MIN = 0.60        # un pick flojo no se publica
PROB_DOBLE = 0.65
MAX_DOBLES = 4
SON_MAX_PARTIDOS = 4
SON_MAX_SELECCIONES = 8
GOLES = ("Goles totales", "Goles por equipo", "Ambos marcan", "Primera parte")

errores = []


def err(donde, txt):
    errores.append(f"[{donde}] {txt}")


def es_jugador(p):
    m = p.get("mercado", "")
    return "(jugador)" in m or m == "Goleador"


def es_mas_goles(p):
    m, s = p.get("mercado", ""), p.get("seleccion", "").lower()
    return m == "Ambos marcan" or (m in GOLES and ("más de" in s or "marca" in s))


def revisar_pick(p, donde, en_segura=False, en_doble=False):
    c = p.get("checks")
    if not isinstance(c, dict):
        err(donde, "falta el bloque checks (bajas, faltan_9_o_creador, favorito_bajas_3_o_mas, copa_con_rotacion...)")
        c = {}
    for k in ("id", "hora", "local", "visitante", "seleccion", "mercado", "cuota", "prob", "motivo", "riesgo"):
        if k not in p:
            err(donde, f"falta el campo {k}")
    cuota, prob = p.get("cuota", 0), p.get("prob", 0)
    if not re.fullmatch(r"\d\d:\d\d", str(p.get("hora", ""))):
        err(donde, "hora no es HH:MM")
    if not (0 < prob < 1):
        err(donde, "prob fuera de 0-1")
    # R1: suelo de cuota y pick flojo
    if cuota < CUOTA_MIN:
        err(donde, f"cuota {cuota} < {CUOTA_MIN}: busca la siguiente línea sólida del partido (otra línea de goles, córners, tarjetas, remates...) o quítalo")
    if prob < PROB_MIN:
        err(donde, f"prob {prob} < {PROB_MIN}: pick flojo, no se publica")
    if not str(c.get("bajas", "")).strip():
        err(donde, "checks.bajas vacío: busca las bajas de los dos equipos (o escribe 'ninguna relevante')")
    faltan = c.get("faltan_9_o_creador")
    if faltan not in ("ninguno", "uno", "los dos"):
        err(donde, "checks.faltan_9_o_creador debe ser 'ninguno', 'uno' o 'los dos'")
    m = p.get("mercado", "")
    # R2: tarjetas solo con el árbitro medido esta temporada
    if m.startswith("Tarjeta"):
        arb = str(c.get("arbitro", ""))
        if not re.search(r"\d", arb):
            err(donde, "tarjetas sin checks.arbitro con su media de ESTA temporada (ej. 'Gil Manzano: 5,1 por partido')")
    # R3: jugador solo titular seguro y con su media medida; nunca en la segura ni en dobles
    if es_jugador(p):
        if c.get("titular_seguro") is not True:
            err(donde, "mercado de jugador sin checks.titular_seguro = true (sin molestias ni dudas)")
        if not re.search(r"\d", str(c.get("media_jugador", ""))):
            err(donde, "mercado de jugador sin checks.media_jugador (sus remates a puerta por partido esta temporada)")
        if en_segura or en_doble:
            err(donde, "un pick de jugador no va en 'la segura' ni en dobles")
    # R4: goles "más" con el 9 o el creador fuera
    mas = es_mas_goles(p) or (m == "Remates a puerta (equipo)" and "partido" in p.get("seleccion", ""))
    if mas and faltan == "los dos":
        err(donde, "a los DOS equipos les falta su 9 o su creador: nada de 'más goles' ni remates del partido")
    if mas and faltan == "uno":
        if prob > 0.70:
            err(donde, "a un equipo le falta su 9 o su creador: 'más goles' como mucho al 70 %")
        if en_segura:
            err(donde, "con el 9 o el creador de un equipo fuera, 'más goles' no va en 'la segura'")
    # R11: "menos goles" nunca si un equipo está obligado a ganar (desde el 11/12/2026: irl-kos 15/11 y get-esc 10/12)
    sel = p.get("seleccion", "").lower()
    if m in GOLES and ("menos de" in sel or "no marca" in sel):
        oblig = c.get("obligado_a_ganar")
        if not isinstance(oblig, bool):
            err(donde, "'menos goles' sin checks.obligado_a_ganar (true si alguno de los dos TIENE que ganar)")
        elif oblig:
            err(donde, "un equipo está obligado a ganar: nada de 'menos goles' (tendrá que salir y el partido se rompe)")
    # R5: copa con rotación: nada de goles
    if c.get("copa_con_rotacion") is True and m in GOLES:
        err(donde, "copa con el favorito rotando: nada de mercados de goles (como mucho gana o gana o empate)")
    # R6: favorito con 3 o más titulares fuera: ni su victoria seca ni hándicap
    if c.get("favorito_bajas_3_o_mas") is True and m in ("1X2", "Handicap"):
        err(donde, "al favorito le faltan 3 o más titulares: ni su victoria seca ni hándicap")
    # R7: hándicap de goles en pausa
    if m == "Handicap":
        if cuota < 1.70:
            err(donde, "hándicap de goles solo a cuota 1,70 o más")
        if en_segura or en_doble:
            err(donde, "hándicap de goles no va en 'la segura' ni en dobles")


def main(ruta):
    d = json.load(open(ruta, encoding="utf-8"))
    picks = d.get("picks", [])
    por = {}
    for p in picks:
        if p.get("id") in por:
            err(p.get("id"), "id repetido")
        por[p.get("id")] = p
    partido = lambda p: (p.get("local"), p.get("visitante"))
    combs = d.get("combinadas", [])
    segura = set(next((c["picks"] for c in combs if c.get("id") == "segura"), []))
    en_dobles = {i for x in d.get("dobles", []) for i in x.get("picks", [])}
    for p in picks:
        revisar_pick(p, p.get("id"), p.get("id") in segura, p.get("id") in en_dobles)

    # combinadas: 3-4 picks, sin repetir pick ni partido, sin "la soñadora" (quitada el 10/12/2026)
    vistos_id, vistos_partido = set(), set()
    for c in combs:
        cid = c.get("id")
        if cid == "sonadora":
            err(cid, "la soñadora combinada ya no se hace (decisión del 10/12/2026): bórrala")
            continue
        ids = c.get("picks", [])
        if not 3 <= len(ids) <= 4:
            err(cid, f"combinada de {len(ids)} picks: tienen que ser 3 o 4")
        partidos_c = set()
        for i in ids:
            if i not in por:
                err(cid, f"pick {i} no existe")
                continue
            if i in vistos_id:
                err(cid, f"pick {i} ya está en otra combinada")
            if partido(por[i]) in partidos_c:
                err(cid, "dos selecciones del mismo partido")
            if partido(por[i]) in vistos_partido:
                err(cid, f"el partido de {i} ya está en otra combinada")
            vistos_id.add(i)
            partidos_c.add(partido(por[i]))
        vistos_partido |= partidos_c

    # dobles
    dobles = d.get("dobles", [])
    if len(dobles) > MAX_DOBLES:
        err("dobles", f"{len(dobles)} dobles: como mucho {MAX_DOBLES}")
    usados = set()
    for x in dobles:
        ids = x.get("picks", [])
        if len(ids) != 2 or any(i not in por for i in ids):
            err(x.get("id"), "un doble lleva 2 picks que existan")
            continue
        if partido(por[ids[0]]) == partido(por[ids[1]]):
            err(x.get("id"), "dos picks del mismo partido")
        for i in ids:
            if i in usados:
                err(x.get("id"), f"pick {i} en dos dobles")
            usados.add(i)
            if por[i].get("prob", 0) < PROB_DOBLE:
                err(x.get("id"), f"pick {i} con prob < {PROB_DOBLE}")
            if re.search(r"flojo|50 ?- ?50", por[i].get("riesgo", ""), re.I):
                err(x.get("id"), f"pick {i} marcado como flojo")

    # soñadora de dos por partido
    for s in d.get("sonadoras", []):
        sid = "sonadora " + str(s.get("id"))
        sel = s.get("selecciones", [])
        full = []
        for x in sel:
            if x.get("ref"):
                if x["ref"] not in por:
                    err(sid, f"ref {x['ref']} no existe en picks")
                else:
                    full.append({**por[x["ref"]], **x})
            else:
                full.append(x)
                if x.get("id") in por:
                    err(sid, f"id {x.get('id')} repetido con un pick")
                revisar_pick(x, f"{sid} · {x.get('id')}")
        if len(sel) > SON_MAX_SELECCIONES:
            err(sid, f"{len(sel)} selecciones: como mucho {SON_MAX_SELECCIONES}")
        if len({partido(p) for p in full}) > SON_MAX_PARTIDOS:
            err(sid, f"más de {SON_MAX_PARTIDOS} partidos: quédate con los más claros")
        cuenta = {}
        for p in full:
            cuenta[partido(p)] = cuenta.get(partido(p), 0) + 1
        if any(v > 2 for v in cuenta.values()):
            err(sid, "más de 2 selecciones de un partido")

    if errores:
        print("\n".join(errores))
        print(f"REVISION_FALLA ({len(errores)} errores)")
        sys.exit(1)
    print("REVISION_OK")


if __name__ == "__main__":
    main(sys.argv[1])
