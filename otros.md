# Otros deportes: PRUEBA SIN DINERO (desde el 15/12/2026)

Decisión del usuario del 15/12/2026, tras la investigación «Apuestas en otros deportes».
Es una PRUEBA: no se apuesta dinero. La web solo lleva la cuenta (aciertos, % frente a la cuota y neto a 1 € por pick).
Si después de varios cientos de picks acierta MÁS de lo que dice la cuota, el usuario decidirá si pasa a dinero real.

## Por qué solo estos
- Combinar picks «seguros» de varios deportes empeora la esperanza: el margen de la casa se multiplica en cada selección.
  Por eso aquí NO hay combinadas: solo picks sueltos.
- Tenis ATP/WTA (circuito principal): es donde hay algo de evidencia de que los favoritos están algo infravalorados,
  sobre todo en rondas finales y torneos grandes (Lahvička 2014). bet365 cobra más margen que Pinnacle (4,8 % frente a 2,3 % en Roland Garros 2025).
- Baloncesto Euroliga y ACB: no hay pruebas de ventaja, pero el horario y las noticias de bajas en castellano nos encajan.
- FUERA: Challenger, ITF, previas y UTR (amaños: todas las alertas de la ITIA de finales de 2025 fueron ahí), tenis de mesa
  (Setka Cup, Liga Pro: ligas no reconocidas por la ITTF), caballos (no hay «casi seguros»), NBA (mercados muy eficientes y
  de madrugada), NFL, NHL, balonmano, voleibol, dardos, snooker y eSports (margen del 8-12 % o amaños).

## Reglas (las comprueba `python3 revisar.py --otros data/otros.json`)
1. Deporte "tenis": solo ATP, WTA, Grand Slam, United Cup, Copa Davis y Billie Jean King Cup. Mercado: solo "Ganador del partido".
2. Deporte "baloncesto": solo Euroliga y ACB. Mercados: "Ganador (prórroga incluida)", "Hándicap (prórroga incluida)" y
   "Total de puntos (prórroga incluida)".
3. Cuota entre 1,25 y 2,20. Prob 0,60 o más (TU análisis, conservador). Nada marcado como flojo.
4. MARGEN: cada pick lleva "cuota_contraria" (la cuota del otro lado del MISMO mercado en la misma casa: el otro jugador,
   el otro equipo, el otro lado del hándicap o el under/over). Margen = 1/cuota + 1/cuota_contraria - 1. Si pasa del 7 %, no se publica.
5. Como mucho 4 picks al día en total, un pick por partido.
6. Cuotas: la de bet365 si la encuentras (cuotas.py si la API trae esa liga, Oddschecker u OddsPortal); si no, la mediana
   del mercado. Di de dónde sale en "nota".
7. Elige por DEPORTE, no por cuota: forma reciente, superficie y ranking/Elo (tenis), bajas y descanso (baloncesto: ojo a
   los dobles partidos de Euroliga en la misma semana), cara a cara, motivación. En "motivo" pon los datos concretos.
8. Tenis: si un jugador viene de un partido muy largo el día anterior, de una lesión o de un torneo en otro continente, dilo en "riesgo".
   Retiradas: se anota como dice bet365.es (si anula la apuesta, "nulo").
9. Si no hay nada claro, ese día no hay picks de otros deportes. Es mejor no publicar que publicar por publicar.

## Formato (data/otros.json)
```json
{"picks": [
  {"id": "2026-12-16-eur-rma-par", "fecha": "2026-12-16", "hora": "20:45", "deporte": "baloncesto",
   "competicion": "Euroliga · Jornada 16", "local": "Real Madrid", "visitante": "Partizan",
   "seleccion": "Real Madrid gana (prórroga incluida)", "mercado": "Ganador (prórroga incluida)",
   "cuota": 1.30, "cuota_contraria": 3.50, "prob": 0.80,
   "motivo": "...datos concretos...", "riesgo": "...", "nota": "cuota de bet365 vía Oddschecker"}
]}
```
- Se AÑADEN picks al final; no se borran ni se cambian los anteriores.
- id único: fecha + abreviaturas. hora en hora de España.
- La rutina de medianoche anota "resultado" ("acierto", "fallo" o "nulo") y "marcador" (tenis: sets "6-4 3-6 7-5";
  baloncesto: "85-79", con la prórroga incluida). No toca nada más.
