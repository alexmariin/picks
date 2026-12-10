# Reglas de la soñadora (pestaña «Soñadoras» de la web)

Desde el 03/12/2026. El usuario quiere aprovechar los datos de jugadores, córners, tarjetas y remates de Winamax, que antes casi no se usaban. Este archivo manda: si el prompt de la rutina dice otra cosa sobre la soñadora, vale lo de aquí.

## Qué es
Una combinada de capricho (la web pone el 1 % de la banca, aparte de los dobles) con DOS selecciones por partido, en los partidos MÁS CLAROS del día: **como mucho 4 partidos y 8 selecciones** (desde el 11/12/2026: con 12-27 selecciones se ganó 1 de 6, aunque las especiales acertaban el 75 %). Cada selección cumple las reglas duras de aprendizaje.md (cuota mínima 1,25 también aquí) y `python3 revisar.py` lo comprueba:

1. **La clásica**: el pick del partido (quién gana, empate no válido, doble oportunidad, goles, ambos marcan…). Si ya está en `picks`, va como `{"ref": "id-del-pick", "tipo": "clasica"}`.
2. **La especial**: la MÁS SÓLIDA de TODO el resto de mercados. No te quedes en uno solo: repasa SIEMPRE, partido a partido, todo lo que haya en `data/cuotas/AAAA-MM-DD-winamax.json` y en las webs de estadísticas:
   - Córners: totales, por equipo, quién saca más, hándicap de córners.
   - Tarjetas: totales, por equipo y tarjeta de un jugador concreto (mira el árbitro).
   - Tiros y remates a puerta: del equipo, del partido y de un jugador («Realiza 1/2 o más remates a puerta», «Realiza 1/2/3 o más remates»).
   - Goleador.
   - Cualquier otro mercado que Winamax ofrezca y se pueda comprobar con estadísticas públicas (nada de fueras de juego, saques de banda ni faltas).

   Compara las opciones con datos (medias a favor y en contra de los últimos 8-10 partidos, casa y fuera, contra quién; por jugador, sus números por partido y si es titular seguro; para tarjetas, el árbitro) y quédate con la que veas más segura, entre el 70 y el 85 %. Elige por fútbol, no por cuota. Mezcla: si en un día todas las especiales salen del mismo mercado, revisa si de verdad es lo mejor en cada partido. Jugadores, solo titulares indiscutibles (a las 9:00 no hay alineaciones).

   En `motivo` di qué otros mercados has mirado y por qué esta es la mejor (ej. «Córners igualados y árbitro de pocas tarjetas; lo más claro son los remates del Betis: 5,8 a puerta en casa, y el rival concede 4,9 fuera»). En `alternativa`, la segunda mejor especial con su %.

3. Si Winamax no ofrece mercados especiales de un partido (pasa en la Copa del Rey y en ligas menores), ese partido va solo con la clásica. Si hay menos de 2 partidos con especial, no hagas soñadora (`"sonadoras": []`).

## Formato en data/dias/AAAA-MM-DD.json
```json
"sonadoras": [{
  "id": "remates",
  "nombre": "La soñadora: dos por partido",
  "descripcion": "Cuota aproximada (producto de todas), que es un capricho de cantidad mínima y que las dos del mismo partido se juegan con «Crea tu apuesta» de Winamax.",
  "selecciones": [
    {"ref": "juv-sas", "tipo": "clasica"},
    {"id": "juv-sas-es", "tipo": "especial", "hora": "21:00", "competicion": "...", "local": "...", "visitante": "...",
     "seleccion": "Juventus: más de 4,5 remates a puerta", "mercado": "Remates a puerta (equipo)", "cuota": 1.13, "prob": 0.8,
     "motivo": "...", "riesgo": "...", "alternativa": "...",
     "checks": {"bajas": "...", "faltan_9_o_creador": "ninguno", "favorito_bajas_3_o_mas": false, "copa_con_rotacion": false}}
  ]
}]
```
- La especial lleva los datos completos de un pick, `"tipo": "especial"` y un id propio (terminado en `-es`). No va en `picks`, ni en dobles, ni en combinadas.
- `mercado`: los nombres de siempre ('Córners', 'Córners por equipo', 'Hándicap de córners', 'Tarjetas', 'Tarjeta (jugador)', 'Remates a puerta (equipo)', 'Remates (equipo)', 'Remates a puerta (jugador)', 'Remates (jugador)', 'Goleador'). La web pone la etiqueta según el mercado.
- `cuota`: la de Winamax del archivo si está; si no, estimada (1 / (prob x 1,10)) y dilo en `riesgo`.
- Ejemplo real: data/dias/2026-12-03.json.

## Al anotar resultados
- Las selecciones con `ref` toman el resultado de su pick: no se tocan.
- Las especiales se anotan como un pick: `resultado`, `marcador` y `dato` con la cifra que decide ("Córners 7-4", "Tarjetas 3-2", "Juventus: 6 remates a puerta", "Solanke: 2 remates a puerta"). Jugador que no juega: "nulo".
- Si una especial falla por algo repetible (jugador que rota, árbitro permisivo, equipo que chuta mucho pero poco a puerta), apunta la lección en aprendizaje.md.
