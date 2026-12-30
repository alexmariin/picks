"""Revisa un día antes de publicarlo: formato y REGLAS DURAS (las lecciones que ya han costado dinero).

Uso:  python3 revisar.py data/dias/AAAA-MM-DD.json
      python3 revisar.py --semanales data/semanales.json   (los picks de la semana)
      python3 revisar.py --otros data/otros.json           (prueba sin dinero de tenis y baloncesto)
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
CONF_DESDE = "2026-12-12"  # desde aquí: confianza obligatoria y «crear apuesta»
CREAR_CUOTA = (1.55, 2.00)
CREAR_PROB_MIN = 0.58
# confianza según la prob conjunta de la apuesta. Doble: producto de los dos picks (máxima desde 0,60, alta desde 0,52).
# Crear apuesta: su prob conjunta (máxima desde 0,72, alta desde 0,64).
UMBRAL_CONF = {"doble": (0.60, 0.52), "crear": (0.72, 0.64)}
def conf_por_prob(p, tipo="doble"):
    mx, al = UMBRAL_CONF[tipo]
    return "maxima" if p >= mx else "alta" if p >= al else "media"
GOLES = ("Goles totales", "Goles por equipo", "Ambos marcan", "Primera parte")
# R19 (análisis del 14/12/2026): las patas de goles de los dobles acertaron 41 de 65 (63 %) con la cuota diciendo 77 %
DOBLES_SIN_GOLES_DESDE = "2026-12-15"
# Desde el 15/12/2026 el usuario apuesta SENCILLAS en bet365 (los dobles perdían en todas sus variantes)
SENCILLAS_DESDE = "2026-12-15"


def es_goles(p):
    m, s = p.get("mercado", ""), p.get("seleccion", "").lower()
    return m in GOLES or m.startswith("Goles") or (" gol" in " " + s and "tarjeta" not in s and "córner" not in s and "remate" not in s)

errores = []


def err(donde, txt):
    errores.append(f"[{donde}] {txt}")


def es_jugador(p):
    m = p.get("mercado", "")
    return "(jugador)" in m or m == "Goleador"


def es_mas_goles(p):
    m, s = p.get("mercado", ""), p.get("seleccion", "").lower()
    return m == "Ambos marcan" or (m in GOLES and ("más de" in s or "marca" in s))


def num_linea(s):
    m = re.search(r"(\d+)[,.](5)", s)
    return float(m.group(1) + ".5") if m else None


def contradice(a, b):
    """Dos patas que no pueden ir juntas o que dejan una franja demasiado estrecha."""
    sa, sb = a.get("seleccion", "").lower(), b.get("seleccion", "").lower()
    if sa == sb:
        return "las dos patas son la misma"
    for x, y in ((sa, sb), (sb, sa)):
        if "más de" in x and "menos de" in y and "gol" in x and "gol" in y and "partido" in x + y:
            mx, mn = num_linea(x), num_linea(y)
            if mx is not None and mn is not None and mn - mx <= 1:
                return f"«{x}» y «{y}» dejan una franja de un solo resultado"
    gana = [s for s in (sa, sb) if re.search(r"\bgana\b", s) and "empate" not in s]
    if len(gana) == 2 and gana[0].split(" gana")[0] != gana[1].split(" gana")[0]:
        return "las dos patas dan ganador a equipos distintos"
    return ""


def revisar_pick(p, donde, en_segura=False, en_doble=False, en_crear=False):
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
    if cuota < CUOTA_MIN and not en_crear:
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
        # R17: "más tarjetas" solo si los DOS tienen motivo para hacer faltas (lev-bmg 05/12, elc-sev-es 11/12, liv-lee 12/12)
        if "más de" in p.get("seleccion", "").lower():
            riv = str(c.get("rivalidad", "")).strip().lower()
            if not riv or riv in ("no", "ninguna", "ninguno", "false"):
                err(donde, "'más tarjetas' sin checks.rivalidad: escribe por qué los DOS harán faltas (derbi, rivalidad, los dos se juegan algo y ninguno se va a encerrar). Si uno se encierra o se conforma con el empate, no hay pick")
    # R18: "menos córners" de UN equipo, no: si el favorito marca pronto, ese equipo sale y los saca (rcl-bod-es 09/12, ars-bou 13/12)
    if "Córners" in m and "menos de" in p.get("seleccion", "").lower() and (m == "Córners por equipo" or ":" in p.get("seleccion", "")):
        err(donde, "'menos córners' de un equipo: no (si va por detrás, sale y los saca). Mejor el total del partido o los córners del que ataca")
    # R3: jugador solo titular seguro y con su media medida; nunca en la segura ni en dobles
    if es_jugador(p):
        if c.get("titular_seguro") is not True:
            err(donde, "mercado de jugador sin checks.titular_seguro = true (sin molestias ni dudas)")
        if not re.search(r"\d", str(c.get("media_jugador", ""))):
            err(donde, "mercado de jugador sin checks.media_jugador (sus remates a puerta por partido esta temporada)")
        if en_segura or en_doble or en_crear:
            err(donde, "un pick de jugador no va en 'la segura', ni en dobles, ni en crear apuesta")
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
    # R16: favorito con 3 o más titulares fuera: tampoco su doble oportunidad ni su empate no válido (wer-bmg 27/11, hsv-s04 11/12)
    if c.get("favorito_bajas_3_o_mas") is True and m in ("Doble oportunidad", "Empate no válido") and c.get("pick_contra_favorito") is not True:
        err(donde, "al favorito le faltan 3 o más titulares: tampoco su 'gana o empate' ni su 'empate no válido' (si el pick es para el rival, checks.pick_contra_favorito: true)")
    # R7: hándicap de goles en pausa
    if m == "Handicap":
        if cuota < 1.70:
            err(donde, "hándicap de goles solo a cuota 1,70 o más")
        if en_segura or en_doble or en_crear:
            err(donde, "hándicap de goles no va en 'la segura', ni en dobles, ni en crear apuesta")



# R24 y R25 (desde el 20/12/2026, rutina de medianoche del 19/12):
# R24: bre-new 19/12 (Brentford o empate, 1-4) con 4 defensas fuera y el checks diciendo favorito_bajas_3_o_mas: false;
#      antes wer-bmg 27/11 y hsv-s04 11/12. Se cuentan las bajas del equipo AL QUE SE APUESTA, sea o no favorito.
# R25: rom-juv 19/12 (Juventus más de 4,5 córners, 3: marcó en el 18' y ganó 0-3); antes bar-cel-es 05/12 y tot-ars-es 06/12.
#      Córners de UN equipo solo si se espera que vaya empatado o por detrás.
NUEVAS_DESDE = "2026-12-20"
CORNERS_EQUIPO_GANA_MIN = 1.70


def revisar_nuevas(p, donde, fecha):
    if str(fecha) < NUEVAS_DESDE:
        return
    c = p.get("checks") or {}
    m = p.get("mercado", "")
    if m in ("1X2", "Doble oportunidad"):
        n = c.get("titulares_fuera_apostado")
        if not isinstance(n, int) or isinstance(n, bool):
            err(donde, "regla dura 24: un «gana» o «gana o empate» lleva checks.titulares_fuera_apostado (número de titulares fuera del equipo AL QUE SE APUESTA, contando los nombres de checks.bajas)")
        elif n >= 3:
            err(donde, f"regla dura 24: al equipo al que apuestas le faltan {n} titulares: ni su victoria ni su gana o empate, sea o no favorito")
    if m == "Córners por equipo":
        cg = c.get("cuota_gana_equipo_corners")
        if not isinstance(cg, (int, float)) or isinstance(cg, bool):
            err(donde, "regla dura 25: córners de un equipo llevan checks.cuota_gana_equipo_corners (la cuota de victoria de ESE equipo)")
        elif cg < CORNERS_EQUIPO_GANA_MIN:
            err(donde, f"regla dura 25: ese equipo gana a {cg} (menos de {CORNERS_EQUIPO_GANA_MIN}): si se adelanta, baja el ritmo y saca pocos córners. Mejor el total del partido o los del rival")
        if c.get("favorito_bajas_3_o_mas") is True and c.get("pick_contra_favorito") is True:
            err(donde, "regla dura 25: el rival (favorito) llega con 3 o más bajas: tu equipo puede ir ganando y sacar pocos córners")


# R26: gen-udi 20/12 (Genoa o empate, 0-2 con el colista; el Genoa había ganado 1 de sus 5 últimos);
#      antes bor-rig 17/12 (Borac o empate, 0-6; 1 de 5). Desde el 21/12/2026.
FORMA_DESDE = "2026-12-21"
FORMA_MIN_VICTORIAS = 2


def revisar_forma(p, donde, fecha):
    if str(fecha) < FORMA_DESDE:
        return
    if p.get("mercado", "") not in ("1X2", "Doble oportunidad"):
        return
    c = p.get("checks") or {}
    v = c.get("victorias_ultimos_5_apostado")
    if not isinstance(v, int) or isinstance(v, bool):
        err(donde, "regla dura 26: un «gana» o «gana o empate» lleva checks.victorias_ultimos_5_apostado (victorias del equipo AL QUE SE APUESTA en sus 5 últimos partidos oficiales)")
    elif v < FORMA_MIN_VICTORIAS:
        err(donde, f"regla dura 26: el equipo al que apuestas solo ha ganado {v} de sus 5 últimos: ni su victoria ni su gana o empate")


# R27: ath-bet 21/12 (más de 9,5 córners, 5-3; Betis sin Lo Celso, Ceballos ni Antony y Athletic sin Guruzeta);
#      antes bet-com-es 09/12 (remates a puerta del partido, 3) y bet-com 09/12 / bet-ray 28/11 (goles).
#      Sin creador o 9 en los DOS equipos tampoco hay volumen de córners del partido. Desde el 22/12/2026.
SIN_CREADORES_DESDE = "2026-12-22"
SIN_CREADORES_EQUIPO_DESDE = "2026-12-31"


def revisar_sin_creadores(p, donde, fecha):
    if str(fecha) < SIN_CREADORES_DESDE:
        return
    c = p.get("checks") or {}
    if c.get("faltan_9_o_creador") != "los dos":
        return
    sel = p.get("seleccion", "").lower()
    if p.get("mercado", "") == "Córners" and "más de" in sel and ":" not in sel:
        err(donde, "regla dura 27: a los DOS equipos les falta su 9 o su creador: nada de «más córners» del partido (ath-bet 21/12, 8 córners)")
    # R30: mun-sun 30/12 (United más de 4,5 remates a puerta, 4; sin Sesko y con Cunha y Mount tocados; Sunderland sin
    #      Xhaka ni Brobbey). Es la causa de la regla 27 (bet-com-es 09/12, ath-bet 21/12) en otro mercado: sin 9 o creador
    #      en los DOS equipos, tampoco remates a puerta de un equipo ni córners de un equipo. Desde el 31/12/2026.
    if str(fecha) >= SIN_CREADORES_EQUIPO_DESDE and p.get("mercado", "") in ("Remates a puerta (equipo)", "Córners por equipo"):
        err(donde, "regla dura 30: a los DOS equipos les falta su 9 o su creador: nada de remates a puerta ni córners de un equipo (mun-sun 30/12, 4 a puerta con 4,5)")


# R28: mun-for 27/12 (Nottingham Forest o empate, 2-0) y bre-new 19/12 (Brentford o empate, 1-4); antes new-sun 06/12.
#      En Premier los mercados de resultado van 9 de 14 (64 %) con la cuota diciendo 74 %; la liga entera, 65 % frente
#      a 75 % con 31 picks (lección del 19/12 sin mejora en una semana). Sus remates a puerta y córners, 3 de 3 y 4 de 5.
#      Desde el 28/12/2026.
PREMIER_DESDE = "2026-12-28"
PREMIER_SOLO_DESDE = "2026-12-30"


def revisar_premier(p, donde, fecha):
    if str(fecha) < PREMIER_DESDE:
        return
    if not str(p.get("competicion", "")).startswith("Premier League"):
        return
    if p.get("mercado", "") in ("1X2", "Doble oportunidad"):
        err(donde, "regla dura 28: en Premier, ni «gana» ni «gana o empate» (64 % frente al 74 % de la cuota). Mejor sus remates a puerta o los córners, o nada")
    # Desde el 30/12/2026 se comprueba la regla 28 entera: en Premier, solo córners (más) y remates a puerta del equipo
    # (hul-lee 29/12, menos de 2,5 en Premier publicado pese a la regla: 0-5).
    if str(fecha) >= PREMIER_SOLO_DESDE and p.get("mercado", "") not in ("Córners", "Córners por equipo", "Remates a puerta (equipo)"):
        err(donde, "regla dura 28: en Premier, solo córners (más) o remates a puerta del equipo (más), o nada")


# R29: hul-lee 29/12 (menos de 2,5, 0-5; al Hull le faltaban Norton-Cuffy, Coyle y Gourna-Douath), eve-ful 06/12
#      (menos de 3,5, 2-2; al Everton le faltaban dos defensas) y ang-rcl 28/11 (Angers menos de 1,5, 2-5; al Lens,
#      dos defensas). Con 2 o más defensas titulares fuera en uno de los dos equipos, nada de «menos goles».
#      checks.defensas_fuera_max: el número de defensas titulares (y mediocentro defensivo) que le faltan al equipo
#      que más tiene fuera, contando nombres de checks.bajas. Desde el 30/12/2026.
MENOS_DEFENSAS_DESDE = "2026-12-30"
MENOS_DEFENSAS_MAX = 1


def revisar_menos_defensas(p, donde, fecha):
    if str(fecha) < MENOS_DEFENSAS_DESDE:
        return
    sel = p.get("seleccion", "").lower()
    if p.get("mercado", "") not in GOLES or not ("menos de" in sel or "no marca" in sel):
        return
    n = (p.get("checks") or {}).get("defensas_fuera_max")
    if not isinstance(n, int) or isinstance(n, bool):
        err(donde, "regla dura 29: 'menos goles' sin checks.defensas_fuera_max (defensas titulares fuera del equipo que más tiene, contando nombres)")
    elif n > MENOS_DEFENSAS_MAX:
        err(donde, f"regla dura 29: faltan {n} defensas titulares en un equipo: nada de 'menos goles' (hul-lee 0-5, eve-ful 2-2, ang-rcl 2-5)")


# LISTA CERRADA DE MERCADOS (regla dura 21, decisión del usuario del 14/12/2026, desde el 16/12/2026).
# Con 215 picks: córners (más) +16 %, menos de 2,5 +16 %, gana o empate +7 %, remates a puerta del equipo +20 %;
# más de 2,5 −13 %, más de 1,5 −11 %, menos de 3,5 −10 %, ambos marcan, gana por 2, empate no válido y tarjetas, peor.
# Bajar de línea (más de 2,5 → 1,5, menos de 3,5 → 4,5, gana → gana o empate) deja la cuota en 1,05-1,17: no se juega.
MERCADOS_CERRADOS_DESDE = "2026-12-16"
GANA_PROB_MIN = 0.75


def tipo_permitido(p):
    """Devuelve (permitido, motivo, apto_para_sencilla)."""
    mer, sel = p.get("mercado", ""), p.get("seleccion", "").lower()
    if mer == "Doble oportunidad":
        if "empate" in sel:
            return True, "", True
        return False, "doble oportunidad sin empate (12): no está en la lista", False
    if mer == "1X2":
        if "empate" in sel or "gana" not in sel:
            return False, "en 1X2 solo «X gana»", False
        return True, "", True
    if mer == "Goles totales":
        if re.search(r"menos de 2,5", sel):
            return True, "", True
        return False, "de goles del partido solo «menos de 2,5» (más de 2,5 −13 %, más de 1,5 −11 %, menos de 3,5 −10 %; bajar de línea no da cuota)", False
    if mer == "Goles por equipo":
        if re.search(r"más de \d", sel):
            return True, "", False
        return False, "de goles de un equipo solo «más de X» (y nunca en sencillas)", False
    if mer in ("Córners", "Córners por equipo"):
        if "más de" in sel:
            return True, "", True
        return False, "de córners solo «más de X»", False
    if mer == "Remates a puerta (equipo)":
        if "más de" in sel:
            return True, "", True
        return False, "de remates a puerta del equipo solo «más de X»", False
    return False, f"el mercado «{mer}» está fuera de la lista cerrada (ambos marcan, empate no válido, hándicap, tarjetas, jugador y goleador pierden contra la cuota)", False


def revisar_lista_cerrada(p, donde):
    ok, motivo, _ = tipo_permitido(p)
    if not ok:
        err(donde, f"regla dura 21: {motivo}. Busca en el mismo partido un mercado de la lista (gana o empate, menos de 2,5, córners: más, remates a puerta del equipo: más) o deja el partido fuera")
        return
    if p.get("mercado") == "1X2":
        if p.get("prob", 0) < GANA_PROB_MIN:
            err(donde, f"regla dura 21: «gana» solo con prob {GANA_PROB_MIN} o más (desde el 03/12 acierta un 73 % con la cuota diciendo 82 %)")
        cge = (p.get("checks") or {}).get("cuota_gana_o_empate")
        if not isinstance(cge, (int, float)):
            err(donde, "regla dura 21: un «gana» lleva checks.cuota_gana_o_empate (la cuota del gana o empate del mismo equipo)")
        elif cge >= CUOTA_MIN:
            err(donde, f"regla dura 21: el gana o empate paga {cge} (1,25 o más): juega el gana o empate, no el «gana»")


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
    en_crear = {pt.get("ref") for x in d.get("dobles", []) if x.get("tipo") == "crear" for pt in x.get("patas", []) if pt.get("ref")}
    nuevo = str(d.get("fecha", "")) >= CONF_DESDE
    for p in picks:
        # un pick publicado que además es pata de crear apuesta sigue con su suelo de cuota (por eso va como "doble")
        revisar_pick(p, p.get("id"), p.get("id") in segura, p.get("id") in en_dobles or p.get("id") in en_crear)
        if str(d.get("fecha", "")) >= MERCADOS_CERRADOS_DESDE:
            revisar_lista_cerrada(p, p.get("id"))
        revisar_nuevas(p, p.get("id"), d.get("fecha", ""))
        revisar_forma(p, p.get("id"), d.get("fecha", ""))
        revisar_sin_creadores(p, p.get("id"), d.get("fecha", ""))
        revisar_premier(p, p.get("id"), d.get("fecha", ""))
        revisar_menos_defensas(p, p.get("id"), d.get("fecha", ""))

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

    # SENCILLAS (desde el 15/12/2026, decisión del usuario): se acabaron los dobles y la «crear apuesta».
    # "sencillas": lista de ids de picks, como mucho 4, de partidos distintos, prob >= 0,65, nada de jugador ni hándicap.
    if str(d.get("fecha", "")) >= SENCILLAS_DESDE:
        if d.get("dobles"):
            err("dobles", "desde el 15/12/2026 no hay dobles ni crear apuesta: pon las apuestas en \"sencillas\" (lista de ids de picks)")
        sen = d.get("sencillas", [])
        if not isinstance(sen, list):
            err("sencillas", "tiene que ser una lista de ids de picks")
            sen = []
        if len(sen) > MAX_DOBLES:
            err("sencillas", f"{len(sen)} sencillas: como mucho {MAX_DOBLES}")
        vistos_s = set()
        for i in sen:
            if i not in por:
                err("sencillas", f"pick {i} no existe")
                continue
            p = por[i]
            if partido(p) in vistos_s:
                err("sencillas", f"{i}: dos sencillas del mismo partido")
            vistos_s.add(partido(p))
            if p.get("prob", 0) < PROB_DOBLE:
                err("sencillas", f"{i} con prob < {PROB_DOBLE}: en las sencillas solo van los picks más claros")
            if re.search(r"flojo|50 ?- ?50", p.get("riesgo", ""), re.I):
                err("sencillas", f"{i} marcado como flojo")
            if es_jugador(p) or p.get("mercado") == "Handicap":
                err("sencillas", f"{i}: ni jugador ni hándicap en las sencillas")
            if str(d.get("fecha", "")) >= MERCADOS_CERRADOS_DESDE and not tipo_permitido(p)[2]:
                err("sencillas", f"{i}: en las sencillas solo gana o empate, gana, menos de 2,5, córners (más) y remates a puerta del equipo (más)")

    # dobles
    dobles = d.get("dobles", [])
    if len(dobles) > MAX_DOBLES:
        err("dobles", f"{len(dobles)} dobles: como mucho {MAX_DOBLES}")
    usados, partidos_crear = set(), set()
    for x in dobles:
        xid = x.get("id")
        if nuevo and x.get("confianza") not in ("media", "alta", "maxima"):
            err(xid, "falta confianza: 'media', 'alta' o 'maxima' (decide el importe: 2 %, 3 % o 4 %)")
        if x.get("tipo") == "crear":
            if not nuevo:
                err(xid, f"crear apuesta solo desde el {CONF_DESDE}")
            patas = []
            for pt in x.get("patas", []):
                if pt.get("ref"):
                    if pt["ref"] not in por:
                        err(xid, f"ref {pt['ref']} no existe en picks")
                        continue
                    if pt["ref"] in usados:
                        err(xid, f"pick {pt['ref']} en dos apuestas")
                    usados.add(pt["ref"])
                    patas.append({**por[pt["ref"]], **pt})
                else:
                    if pt.get("id") in por:
                        err(xid, f"id {pt.get('id')} repetido con un pick")
                    revisar_pick(pt, f"{xid} · {pt.get('id')}", en_crear=True)
                    patas.append(pt)
            if len(patas) != 2:
                err(xid, "crear apuesta lleva exactamente 2 patas")
                continue
            if partido(patas[0]) != partido(patas[1]):
                err(xid, "las dos patas de crear apuesta tienen que ser del MISMO partido (si no, es un doble)")
            if partido(patas[0]) in partidos_crear:
                err(xid, "dos crear apuesta del mismo partido")
            partidos_crear.add(partido(patas[0]))
            choque = contradice(*patas)
            if choque:
                err(xid, f"patas que no encajan: {choque}")
            cuota, prob = x.get("cuota", 0), x.get("prob", 0)
            if not CREAR_CUOTA[0] <= cuota <= CREAR_CUOTA[1]:
                err(xid, f"cuota conjunta {cuota}: tiene que estar entre {CREAR_CUOTA[0]} y {CREAR_CUOTA[1]} (la de «Crear apuesta» de Winamax; si es estimada, cuota_estimada: true)")
            if prob < CREAR_PROB_MIN:
                err(xid, f"prob conjunta {prob} < {CREAR_PROB_MIN}")
            pmin = min(p.get("prob", 1) for p in patas)
            pprod = patas[0].get("prob", 1) * patas[1].get("prob", 1)
            if prob > pmin + 1e-9:
                err(xid, f"prob conjunta {prob} mayor que la de su pata más floja ({pmin}): imposible")
            if prob < pprod - 0.02:
                err(xid, f"prob conjunta {prob} menor que el producto de las patas ({pprod:.2f}): entonces no van de la mano, haz un doble")
            if x.get("confianza") in ("media", "alta", "maxima") and x["confianza"] != conf_por_prob(prob, "crear"):
                err(xid, f"confianza '{x['confianza']}' no cuadra con prob {prob}: le toca '{conf_por_prob(prob, 'crear')}'")
            if len(str(x.get("motivo", ""))) < 30:
                err(xid, "falta motivo: por qué las dos patas van de la mano")
            continue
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
            # R19: en los dobles, nada de goles (desde el 15/12/2026)
            if str(d.get("fecha", "")) >= DOBLES_SIN_GOLES_DESDE and es_goles(por[i]):
                err(x.get("id"), f"pick {i} es de goles ({por[i].get('mercado')}): en los dobles solo resultado, córners, remates de equipo o tarjetas (regla dura 19). Déjalo suelto o en una combinada")
        pj = por[ids[0]].get("prob", 0) * por[ids[1]].get("prob", 0)
        if nuevo and x.get("confianza") in ("media", "alta", "maxima") and x["confianza"] != conf_por_prob(pj):
            err(x.get("id"), f"confianza '{x['confianza']}' no cuadra con prob {pj:.2f} (producto de los dos picks): le toca '{conf_por_prob(pj)}'")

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


# PICKS DE LA SEMANA (decisión del usuario del 14/12/2026): uno de lunes a jueves (se publica el lunes) y otro de
# viernes a domingo (se publica el viernes). Juntan los picks que LA CASA ve más seguros (cuota más baja) de esos días.
# En la simulación con 5 semanas, ese criterio ganó 3 de 5; elegido por mi prob, 0 de 5.
SEM_PATAS = (2, 5)
SEM_CUOTA_PATA = (1.15, 1.50)
SEM_CUOTA_TOTAL = (1.80, 3.00)
SEM_PROB_PATA = 0.75
SEM_DIAS = {"entre": (0, 3), "finde": (4, 6)}  # lunes=0 … domingo=6


def main_semanales(ruta):
    import datetime
    d = json.load(open(ruta, encoding="utf-8"))
    ss = d.get("semanales")
    if not isinstance(ss, list):
        err("semanales", "el archivo es {\"semanales\": [ ... ]}")
        ss = []
    ids = set()
    for s in ss:
        sid = s.get("id", "?")
        if sid in ids:
            err(sid, "id repetido")
        ids.add(sid)
        tipo = s.get("tipo")
        if tipo not in SEM_DIAS:
            err(sid, "tipo tiene que ser 'entre' (lunes a jueves) o 'finde' (viernes a domingo)")
            continue
        try:
            desde, hasta = datetime.date.fromisoformat(s["desde"]), datetime.date.fromisoformat(s["hasta"])
        except Exception:
            err(sid, "desde y hasta tienen que ser fechas AAAA-MM-DD")
            continue
        lo, hi = SEM_DIAS[tipo]
        if not (lo <= desde.weekday() <= hi and lo <= hasta.weekday() <= hi and 0 <= (hasta - desde).days <= 3):
            err(sid, f"«{tipo}» va de {'lunes a jueves' if tipo == 'entre' else 'viernes a domingo'} de la misma semana")
        patas = s.get("patas", [])
        if not SEM_PATAS[0] <= len(patas) <= SEM_PATAS[1]:
            err(sid, f"{len(patas)} patas: entre {SEM_PATAS[0]} y {SEM_PATAS[1]}")
        partidos, cuota = set(), 1.0
        for i, p in enumerate(patas):
            donde = f"{sid}/{p.get('id', i)}"
            revisar_pick(p, donde, en_doble=True, en_crear=True)
            revisar_nuevas(p, donde, s.get("publicado", s.get("desde", "")))
            revisar_forma(p, donde, s.get("publicado", s.get("desde", "")))
            revisar_sin_creadores(p, donde, s.get("publicado", s.get("desde", "")))
            revisar_premier(p, donde, s.get("publicado", s.get("desde", "")))
            revisar_menos_defensas(p, donde, s.get("publicado", s.get("desde", "")))
            ok, motivo, apta = tipo_permitido(p)
            if not ok or not apta:
                err(donde, "regla dura 21: solo gana o empate, «X gana», menos de 2,5, córners (más) y remates a puerta del equipo (más)")
            elif p.get("mercado") == "1X2" and p.get("prob", 0) < GANA_PROB_MIN:
                err(donde, f"«gana» solo con prob {GANA_PROB_MIN} o más")
            try:
                f = datetime.date.fromisoformat(p.get("fecha", ""))
                if not desde <= f <= hasta:
                    err(donde, f"la pata es del {f}, fuera de {desde} a {hasta}")
            except Exception:
                err(donde, "cada pata lleva su fecha (AAAA-MM-DD)")
            c = p.get("cuota", 0)
            if not SEM_CUOTA_PATA[0] <= c <= SEM_CUOTA_PATA[1]:
                err(donde, f"cuota {c}: cada pata entre {SEM_CUOTA_PATA[0]} y {SEM_CUOTA_PATA[1]} (las que la casa ve más seguras, sin regalar cuota)")
            if p.get("prob", 0) < SEM_PROB_PATA:
                err(donde, f"prob {p.get('prob')} < {SEM_PROB_PATA}: aquí solo lo más seguro de la semana")
            if re.search(r"flojo|50 ?- ?50", p.get("riesgo", ""), re.I):
                err(donde, "marcada como floja")
            k = (p.get("local"), p.get("visitante"))
            if k in partidos:
                err(donde, "dos patas del mismo partido")
            partidos.add(k)
            cuota *= c or 1
        if patas and not SEM_CUOTA_TOTAL[0] <= cuota <= SEM_CUOTA_TOTAL[1]:
            err(sid, f"cuota total {cuota:.2f}: entre {SEM_CUOTA_TOTAL[0]} y {SEM_CUOTA_TOTAL[1]}")
    if errores:
        print("\n".join(errores))
        print(f"REVISION_FALLA ({len(errores)} errores)")
        sys.exit(1)
    print("REVISION_OK")


# OTROS DEPORTES (decisión del usuario del 15/12/2026): PRUEBA SIN DINERO de tenis ATP/WTA y baloncesto Euroliga/ACB.
# Sale de la investigación del 15/12/2026 (otros.md): son los únicos con algo de evidencia o encaje práctico;
# Challenger, ITF, tenis de mesa, caballos, NBA, NFL, NHL y deportes de nicho quedan fuera (margen alto o amaños).
OTROS_DESDE = "2026-12-15"
OTROS_COMPETICIONES = {
    "tenis": ("ATP", "WTA", "Grand Slam", "Australian Open", "Roland Garros", "Wimbledon", "US Open", "United Cup", "Copa Davis", "Billie Jean King"),
    "baloncesto": ("Euroliga", "ACB"),
}
OTROS_PROHIBIDAS = ("challenger", "itf", "utr", "exhibici", "125", "futures", "qualy", "previa")
OTROS_MERCADOS = {
    "tenis": ("Ganador del partido",),
    "baloncesto": ("Ganador (prórroga incluida)", "Hándicap (prórroga incluida)", "Total de puntos (prórroga incluida)"),
}
OTROS_CUOTA = (1.25, 2.20)
OTROS_PROB_MIN = 0.60
OTROS_MARGEN_MAX = 0.07   # margen del mercado = 1/cuota + 1/cuota_contraria - 1
OTROS_MAX_DIA = 4


def main_otros(ruta):
    import datetime
    d = json.load(open(ruta, encoding="utf-8"))
    ps = d.get("picks")
    if not isinstance(ps, list):
        err("otros", "el archivo es {\"picks\": [ ... ]}")
        ps = []
    ids, por_dia, partidos = set(), {}, set()
    for i, p in enumerate(ps):
        pid = p.get("id", f"#{i}")
        donde = f"otros/{pid}"
        if pid in ids:
            err(donde, "id repetido")
        ids.add(pid)
        for c in ("id", "fecha", "hora", "deporte", "competicion", "local", "visitante", "seleccion", "mercado", "cuota", "cuota_contraria", "prob", "motivo", "riesgo"):
            if p.get(c) in (None, ""):
                err(donde, f"falta el campo {c}")
        try:
            fecha = datetime.date.fromisoformat(p.get("fecha", "")).isoformat()
        except Exception:
            err(donde, "fecha tiene que ser AAAA-MM-DD")
            continue
        if not re.fullmatch(r"\d\d:\d\d", str(p.get("hora", ""))):
            err(donde, "hora 'HH:MM' (hora de España)")
        if p.get("resultado") not in (None, "acierto", "fallo", "nulo"):
            err(donde, "resultado: acierto, fallo o nulo")
        if fecha < OTROS_DESDE:
            continue
        dep = p.get("deporte")
        if dep not in OTROS_COMPETICIONES:
            err(donde, "deporte: 'tenis' (ATP/WTA) o 'baloncesto' (Euroliga/ACB). El resto se descartó en la investigación")
            continue
        comp = str(p.get("competicion", ""))
        if not any(c.lower() in comp.lower() for c in OTROS_COMPETICIONES[dep]) or any(x in comp.lower() for x in OTROS_PROHIBIDAS):
            err(donde, f"competición «{comp}»: solo {', '.join(OTROS_COMPETICIONES[dep])} (nada de Challenger, ITF ni previas: amaños)")
        if p.get("mercado") not in OTROS_MERCADOS[dep]:
            err(donde, f"mercado «{p.get('mercado')}»: en {dep} solo {', '.join(OTROS_MERCADOS[dep])}")
        c, cc, pr = p.get("cuota") or 0, p.get("cuota_contraria") or 0, p.get("prob") or 0
        if not OTROS_CUOTA[0] <= c <= OTROS_CUOTA[1]:
            err(donde, f"cuota {c}: entre {OTROS_CUOTA[0]} y {OTROS_CUOTA[1]}")
        if not 0 < pr <= 1:
            err(donde, "prob entre 0 y 1")
        elif pr < OTROS_PROB_MIN:
            err(donde, f"prob {pr} < {OTROS_PROB_MIN}")
        if c > 1 and cc > 1:
            margen = 1 / c + 1 / cc - 1
            if margen > OTROS_MARGEN_MAX:
                err(donde, f"margen del mercado {margen:.1%} > {OTROS_MARGEN_MAX:.0%}: la casa cobra demasiado, no se publica")
            if margen < 0:
                err(donde, "cuota_contraria imposible (margen negativo): revisa las cuotas")
        else:
            err(donde, "cuota y cuota_contraria mayores que 1 (la cuota del otro lado del mismo mercado)")
        if re.search(r"flojo|50 ?- ?50", p.get("riesgo", ""), re.I):
            err(donde, "marcado como flojo")
        k = (fecha, p.get("local"), p.get("visitante"))
        if k in partidos:
            err(donde, "dos picks del mismo partido")
        partidos.add(k)
        por_dia[fecha] = por_dia.get(fecha, 0) + 1
    for f, n in por_dia.items():
        if n > OTROS_MAX_DIA:
            err(f"otros/{f}", f"{n} picks ese día: como mucho {OTROS_MAX_DIA}")
    if errores:
        print("\n".join(errores))
        print(f"REVISION_FALLA ({len(errores)} errores)")
        sys.exit(1)
    print("REVISION_OK")


if __name__ == "__main__":
    if sys.argv[1] == "--semanales":
        main_semanales(sys.argv[2] if len(sys.argv) > 2 else "data/semanales.json")
    elif sys.argv[1] == "--otros":
        main_otros(sys.argv[2] if len(sys.argv) > 2 else "data/otros.json")
    else:
        main(sys.argv[1])
