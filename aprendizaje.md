# Aprendizaje de los picks

Este archivo es la memoria del analista. Cada día, antes de elegir picks, se lee entero; después de anotar resultados, se actualiza.

## Cómo usarlo (reglas para no engañarse)
- Los números de abajo los rehace `python3 estadisticas.py`. No los edites a mano.
- **Muestra pequeña = ruido.** Con menos de 20 picks en un grupo, un % alto o bajo no demuestra nada: como mucho es una pista. No cambies criterios por 2 o 3 fallos.
- **Calibración:** si en una franja el "% real" queda más de 10 puntos por debajo del "% que dije" con 20 picks o más, baja tus probabilidades en esa franja. Si queda por encima, puedes subirlas un poco.
- **El objetivo no es solo acertar mucho, es ganar dinero.** Un 90 % de aciertos a cuota 1,10 pierde dinero. Mira también la columna "Neto". Si un mercado acierta mucho pero da neto negativo, las cuotas son demasiado bajas para el riesgo.
- Cada lección debe tener fecha y el pick que la originó, y solo se escribe si es una causa concreta y repetible, no mala suerte.
- **Compara siempre con la cuota, no solo con lo que dijiste.** Las tablas tienen la columna «% que daba la cuota» (1/cuota). Acertar un 80 % a cuota 1,20 es acertar MENOS que la casa (83 %). Un mercado, liga o tipo de pick solo es bueno si su «% real» supera esa columna con 20 picks o más. Mira cada noche la tabla «Picks dentro de dobles frente a sueltos»: es donde se juega el dinero.

## Reglas duras (desde el 11/12/2026, ampliadas el 12/12/2026 dos veces, el 13/12/2026, el 14/12/2026 y el 15/12/2026; desde el 15/12/2026 se apuestan SENCILLAS en bet365, ver la regla 20; desde el 16/12/2026 LISTA CERRADA DE MERCADOS, ver la regla 21; desde el 17/12/2026 reglas 22 y 23; desde el 20/12/2026 reglas 24 y 25; las comprueba `python3 revisar.py data/dias/AAAA-MM-DD.json`)
Salen de lecciones que se escribieron y luego se volvieron a saltar (Betis sin Lo Celso el 28/11 y el 09/12; tarjetas sin árbitro el 05/12 y el 06/12; cuotas bajas casi todos los días desde el 03/12). Ya no basta con leerlas: si `revisar.py` no da REVISION_OK, el día no se publica. Se elige por fútbol; si un pick no pasa, se busca la siguiente línea sólida del MISMO partido (otra línea de goles, córners, tarjetas, remates...) o se quita.
1. **Cuota mínima 1,25** en todo (picks, dobles, especiales de la soñadora). Decisión del usuario del 10/12: por debajo de 1,20 se acertaba un 77 % y hacía falta un 89 % para no perder (-13 %). No es buscar valor: es no jugar líneas que no pagan.
2. **Nada flojo**: prob mínima 0,60; en dobles, 0,65.
3. **Tarjetas** solo con la media del árbitro de ESTA temporada en `checks.arbitro`. Sin árbitro tarjetero o sin rivalidad, no hay "más tarjetas". "Tarjetas de un equipo" solo del que tendrá que perseguir el resultado.
4. **Jugador** (remates, goleador) solo con `checks.titular_seguro: true` (sin molestias ni dudas en la previa) y su media de esta temporada en `checks.media_jugador`. Nunca en "la segura" ni en dobles.
5. **9 o creador fuera** (`checks.faltan_9_o_creador`): si les falta a los dos, nada de "más goles" ni remates del partido; si a uno, "más goles" como mucho al 70 % y fuera de "la segura".
6. **Copa con rotación** (`checks.copa_con_rotacion`): nada de mercados de goles; como mucho gana o gana o empate.
7. **Favorito con 3 o más titulares fuera** (`checks.favorito_bajas_3_o_mas`): ni su victoria seca ni hándicap.
8. **Hándicap de goles** solo a 1,70 o más, nunca en "la segura" ni en dobles.
9. **Combinadas** de 3 o 4, sin repetir pick ni partido. **La soñadora combinada ya no se hace** (1 de 20 y -16 u) y la web ya no muestra la soñadora de los dobles (1 de 15).
10. **Soñadora de dos por partido**: como mucho 4 partidos y 8 selecciones (con 15-27 se ganó 1 de 6).
11. **"Menos goles" nunca si un equipo está obligado a ganar** (`checks.obligado_a_ganar`, obligatorio en todo "menos de" o "no marca"). Fallos: irl-kos 15/11 (3-0) y get-esc 10/12 (4-1). El que tiene que ganar sale a por el partido y se rompe.
12. **Victoria seca del favorito local a cuota menor de 1,35 contra un rival que se va a encerrar y salir a la contra: no.** Mejor sus córners, sus remates a puerta o el total de goles. Fallos: bou-hul y rcl-hav 05/12, bou-plz 10/12 (dominó y perdió 2-3). No se puede comprobar con los checks: se repasa a mano.
13. **Confianza en cada apuesta** (desde el 12/12/2026): cada doble y cada «crear apuesta» lleva `"confianza": "media" | "alta" | "maxima"`, que decide el importe (2 %, 3 % o 4 % de la banca). No se elige a ojo: sale de la prob. Doble (producto de los dos picks): máxima desde 0,60, alta desde 0,52. Crear apuesta (su prob conjunta): máxima desde 0,72, alta desde 0,64.
14. **Crear apuesta** (desde el 12/12/2026, idea sacada de cómo trabaja un tipster verificado: un solo pick por partido a 1,60-1,90): dos patas del MISMO partido que van de la mano (si pasa una, la otra es más probable). Ejemplos buenos: «Juventus gana y menos de 4,5 goles», «X2 y más de 1,5 goles», «el favorito marca en la 1.ª parte y más de 3,5 córners en la 1.ª parte». Cuota conjunta entre 1,55 y 2,00 (la de «Crear apuesta» de Winamax; si no está, estímala y pon `cuota_estimada: true`). Prob conjunta mínima 0,58, nunca mayor que la de la pata más floja ni menor que el producto de las dos (si es menor, no van de la mano: haz un doble). Nada de patas que se contradigan, de jugador ni de hándicap. Lleva `motivo` (por qué van juntas). Cuenta en el máximo de 4 apuestas al día junto a los dobles. Las patas pueden tener cuota por debajo de 1,25 (la cuota que cuenta es la conjunta).
15. **Remates y tarjetas de equipo** primero: córners, tarjetas y remates aciertan un 75 % (27 de 36) frente al 62-67 % de los goles. En cada partido, antes de dar un mercado de goles, mira si hay una línea de remates a puerta del equipo, tarjetas (con árbitro medido) o córners igual de sólida, y si la hay, prefiérela.
16. **Favorito con 3 o más titulares fuera** (`checks.favorito_bajas_3_o_mas`, desde el 12/12/2026): tampoco su «gana o empate» ni su «empate no válido». Fallos: wer-bmg 27/11 (3-3) y hsv-s04 11/12 (Hamburgo sin Poulsen y 4 titulares más, 1-3). Si el pick es para el rival, pon `checks.pick_contra_favorito: true`. En ese partido, mejor goles, tarjetas (con árbitro) o córners del rival.
17. **«Más tarjetas» solo si los DOS equipos tienen motivo para hacer faltas** (`checks.rivalidad`, desde el 13/12/2026): derbi, rivalidad o los dos se juegan algo y ninguno se va a encerrar. Si uno se encierra o se conforma con el empate, no hay pick, aunque el árbitro sea tarjetero. Fallos: lev-bmg 05/12 (Gladbach encerrado, 10 faltas), elc-sev-es 11/12 (0-0 sin tensión) y liv-lee 12/12 (Leeds a por el 0-0, 8 faltas; 3 tarjetas con Attwell).
18. **«Menos córners» de UN equipo, no** (desde el 14/12/2026). Si el favorito marca pronto, el pequeño tiene que salir y los saca. Fallos: rcl-bod-es 09/12 (Bodø 6 tras ir 2-0 abajo) y ars-bou 13/12 (Bournemouth 6 tras el 1-0 del 9'). Mejor el total del partido o los córners del que ataca.
21. **LISTA CERRADA DE MERCADOS (desde el 16/12/2026, decisión del usuario del 14/12/2026).** Solo se publican picks de: **gana o empate**, **menos de 2,5 goles del partido**, **córners: más** (del partido o de un equipo), **remates a puerta del equipo: más**, **más de X goles de un equipo** (nunca en sencillas) y **«X gana»** con dos condiciones: prob 0,75 o más y `checks.cuota_gana_o_empate` por debajo de 1,25 (si el gana o empate paga 1,25 o más, se juega ese). Fuera todo lo demás: más de 2,5, más de 1,5, menos de 3,5 o más, ambos marcan, gana por 2, empate no válido, tarjetas, jugador y goleador. Si un partido no tiene nada de la lista que llegue a 1,25, se queda fuera. Por qué (215 picks, rentabilidad a 1 u): córners más +16 %, menos de 2,5 +16 %, remates a puerta del equipo +20 % (5), gana o empate +7 %; más de 2,5 −13 % (26), más de 1,5 −11 % (22), menos de 3,5 −10 % (12), «gana» −11 % desde el 03/12 (15). Bajar de línea NO arregla nada: más de 2,5 → 1,5, menos de 3,5 → 4,5 o gana → gana o empate habrían salvado 12 fallos, pero a cuotas de 1,05-1,17 (debajo del suelo) y sin ganar dinero. De los 7 «gana» fallados, solo 2 fueron empates: los demás los perdió el favorito. La sonadora sigue con sus reglas (sonadoras.md). Lo comprueba revisar.py. REVISIÓN SEMANAL (rutina de medianoche, la noche del domingo al lunes): mira la tabla por mercado frente al «% que daba la cuota»; si un mercado de la lista baja de la cuota con 20 picks o más, dilo en una lección, y si uno de los quitados volviera a ir por encima (con sus picks de la soñadora), dilo también. Quitar o volver a meter un mercado lo decide el usuario: no cambies esta regla ni revisar.py por tu cuenta.
20. **SENCILLAS EN BET365 (desde el 15/12/2026, decisión del usuario): se acabaron los dobles, la «crear apuesta» y el importe por confianza.** Las reglas 13, 14 y 19 quedan solo como historial. Cada día, en el campo `"sencillas"` del JSON, una lista de 0 a 4 ids de picks: los más claros del día, de partidos distintos, con prob 0,65 o más, sin nada flojo, ni jugador, ni hándicap. Cada una va al 2 % de la banca. El campo `"dobles"` va vacío. Si ningún pick es claro, 0 sencillas: no apostar es mejor que forzar. Las cuotas son las de bet365 (`cuotas.py` las saca si la API las trae; si no, usa la mediana del mercado y avisa de que hay que mirar la real en bet365). Por qué: con 215 picks, los dobles perdían un 30 % (27 ganados, 35 perdidos) y sus patas acertaban un 68 % con la cuota diciendo 77 %; los picks sueltos de esos mismos días iban +3 %. Winamax tenía un 11 % de margen.
19. **En los dobles, nada de mercados de goles** (más o menos de X, goles de un equipo, ambos marcan, primera parte), desde el 15/12/2026. Análisis del 14/12 con 178 picks de días con dobles: las patas de goles de los dobles acertaron 41 de 65 (63 %) cuando la cuota daba un 77 %; sueltos, los mismos mercados van a la par con la cuota. Los dobles se hacen con resultado (gana, gana o empate), córners, remates a puerta de equipo o tarjetas con árbitro medido y rivalidad. Los goles van sueltos, en combinadas o en «crear apuesta». Si no hay 2 patas así, se publican menos dobles: es mejor que forzarlos.
22. **Copa con rotación: nada de córners** (`checks.copa_con_rotacion`, desde el 17/12/2026). Amplía la regla 6: en copa con el favorito rotando solo cabe gana o gana o empate. Fallos: mci-bra 15/12 (más de 8,5, salieron 8: el City ganó 5-0 y bajó el ritmo) y bol-pal 15/12 (más de 7,5, salieron 4: el Bolonia rotó y empató 1-1 con un Palermo que tuvo más balón). Las dos eran las sencillas del día. Lo comprueba revisar.py.
23. **Una sencilla solo si su prob llega a la cuota** (desde el 17/12/2026): `prob` igual o mayor que 1/cuota. Si la rutina cree que acierta menos que la casa, no se apuesta (mejor 0 sencillas). Fallos: mci-bra (68 % a 1,36, la cuota daba 74 %) y bol-pal (72 % a 1,29, daba 78 %). No sirve inflar la prob para pasar: recuerda la calibración (de 0,75 para arriba, solo con un dato que la casa no tenga). Lo comprueba revisar.py.
24. **Bajas del equipo AL QUE SE APUESTA, no solo del favorito** (desde el 20/12/2026). Todo «gana» y «gana o empate» lleva `checks.titulares_fuera_apostado`: el número de titulares que le faltan al equipo del pick, contando los nombres de `checks.bajas`. Con 3 o más, ni su victoria ni su gana o empate, sea favorito o no. Fallos: wer-bmg 27/11, hsv-s04 11/12 y bre-new 19/12 (Brentford sin Collins, Hickey, Rico Henry ni Schuster: 1-4; el checks decía `favorito_bajas_3_o_mas: false`). Lo comprueba revisar.py.
25. **Córners de UN equipo solo si se espera que vaya empatado o por detrás** (desde el 20/12/2026). Llevan `checks.cuota_gana_equipo_corners` (la cuota de victoria de ese equipo): por debajo de 1,70, no. Y tampoco si el rival es el favorito y llega con 3 o más bajas (`favorito_bajas_3_o_mas` y `pick_contra_favorito`): el favorito tocado sigue atacando y tu equipo puede ir ganando. Fallos: bar-cel-es 05/12 (Barça, 2), tot-ars-es 06/12 (3) y rom-juv 19/12 (Juve marcó en el 18', ganó 0-3 y sacó 3; la Roma, 8). Mejor el total del partido. Lo comprueba revisar.py.
Cada pick y cada especial lleva el bloque `checks` (ver sonadoras.md y el prompt de la rutina).

## Lo que dicen los números (análisis completo del 14/12/2026, 215 picks del 12/11 al 13/12)
- **Acertamos casi igual que la casa, no más.** 73 % real frente al 75 % que daba la cuota (con su margen). No hay ventaja demostrada: elegir «por fútbol» sale como la propia cuota. Por eso, que un pick «se vea muy seguro» no basta; la casa ya lo sabe.
- **Los picks que metemos en dobles son los peores**: 68 % frente al 77 % de la cuota (120 picks, -13 %). Los que se quedan sueltos esos mismos días: 76 % frente al 73 % (+3 %). Los picks que más seguros parecen a la rutina son los más sobrevalorados.
- **Los dobles pierden en todas sus variantes**: 27 ganados y 35 perdidos, -19 u a 1 u cada uno. Con 0, 1 o 2 patas de goles: -21 %, -48 % y -15 %. Ninguno es rentable.
- **Winamax se queda mucho**: margen medio del 11,3 % en el 1X2 (310 partidos guardados en data/cuotas) y sus cuotas son un 5,6 % más bajas que la mediana de las casas. En un doble ese margen se paga dos veces.
- **Lo que va por encima de la cuota** (pistas, poca muestra): córners del partido (71 % frente a 72 %, 14 picks, tras perder mci-bra y bol-pal el 15/12: ya no va por encima), remates a puerta de equipo (8 de 8 tras mci-hul y bar-rso el 19/12), doble oportunidad (84 % frente a 79 %), «menos de 2,5» (75 % frente a 65 %, 16 picks), favorito visitante (86 % frente a 76 %, 28 picks), Serie A (88 % frente a 77 %, 25 picks: ya pasa de 20).
- **Lo que va por debajo**: «más de 2,5» (62 % frente a 72 %, 26 picks), «más de 1,5» (77 % frente a 87 %, 22 picks), tarjetas (2 de 5), empate no válido (3 de 6 y 5 nulos), hándicap (3 de 6), Ligue 1 (55 % frente a 79 %), Premier (63 % frente a 76 %, 27 picks), LaLiga (69 % frente a 76 %, 26) y Bundesliga (63 % frente a 76 %, 19); picks a cuota < 1,30 (74 % frente a 84 %, 85 picks).
- **Calibración**: cuando la rutina dice 70-79 %, sale un 70 % y la cuota daba un 79 %. Cuando dice 60-69 %, sale un 73 %. Las probabilidades altas están infladas: no subas de 0,75 sin un dato concreto que la casa no tenga en cuenta (bajas confirmadas a última hora, rotación anunciada).
- **Fuentes**: desde la nube, WebFetch no abre webs de estadísticas (FotMob, FootyStats, LaLiga, Kicker, Squawka…); todo sale de resúmenes del buscador. Las medias de árbitros y equipos de pocos partidos son menos fiables: ponlo en el riesgo. Si una lección nueva se repite (segundo fallo por la misma causa), conviértela en regla dura aquí y, si se puede comprobar con los checks, añádela a revisar.py.

## Lecciones (las escribe el analista, la más nueva arriba)
- 2026-12-19 · gal-ala (pata del pick del finde, DINERO REAL: Galatasaray gana a 1,17, 1-1): marcó Torreira en el 10' y no hizo el segundo; el Alanyaspor empató en el 89'. Le faltaban Osimhen (su máximo goleador) y Leão, y el riesgo ya decía que había encajado en sus 5 últimos en casa. Sin su 9, el favorito se queda en 1-0 y un gol tardío lo tumba: es lo de bod-las, com-aek y bay-pad (24/11), ahora en el «gana». Con esto, el pick del finde ya está perdido. Haré: en los picks de la semana, ningún «gana» de un favorito al que le falta su 9 o su creador (`faltan_9_o_creador` distinto de «ninguno»); si vuelve a pasar, regla dura.
- 2026-12-19 · bre-new (Brentford o empate, 1-4) → REGLA DURA 24: Kelleher vio la roja en el 31' con 1-0 (la 4.ª roja del Brentford en 16 jornadas) y el Newcastle marcó 4. La roja es en parte mala suerte, pero el Brentford jugaba sin cuatro defensas (Collins, Hickey, Rico Henry y Schuster: estaba en el riesgo) y el checks puso `favorito_bajas_3_o_mas: false`. Ese check era falso: el checks hay que rellenarlo contando nombres, no a ojo. Premier ya va 17 de 27 (63 % frente al 76 % de la cuota, −17 %): con 20 o más picks y 13 puntos por debajo. Haré: en Premier, prob como mucho 0,70 y solo si llega a 1/cuota; si dentro de una semana sigue igual, regla dura.
- 2026-12-19 · rom-juv (Juventus más de 4,5 córners, 3; Roma 8) → REGLA DURA 25: elegí los córners de la Juve porque «iba por detrás en la tabla», pero a la Roma le faltaban cinco titulares: la Juve marcó en el 18', se fue 0-2 al descanso y dejó el balón a la Roma. Es la causa de la lección del 05/12 (el que gana cómodo saca pocos córners), que ya había costado bar-cel-es y tot-ars-es. mil-com (Como más de 4,5, 5) acertó por los pelos con el mismo planteamiento (Milan con bajas). Córners por equipo va 3 de 5 (60 % frente a 75 %).
- 2026-12-17 · bor-rig (Borac o empate, 0-6; no era sencilla): el Riga marcó en el 5' y en la segunda parte hizo 5 más; el Borac, ya casi fuera, se hundió (su peor derrota europea). El «favorito» había ganado 1 de 5 y venía de perder: no era favorito por fútbol, solo por jugar en casa. El checks decía «ninguna relevante conocida» sin parte de bajas: eso no es comprobar, es no saber. Conference League va 4 de 8 (50 % frente al 75 % de la cuota), casi todo con cuota ESTIMADA. Haré: en Conference y ligas pequeñas sin parte de bajas, escribir en checks.bajas «sin datos» (no «ninguna») y no dar «gana o empate» a un local que gana menos de 2 de sus 5 últimos; si se repite, regla dura.
- 2026-12-15 · mci-bra y bol-pal (más córners del partido en copa con rotación; las DOS sencillas del día, 0 de 2) → REGLAS DURAS 22 y 23: el City marcó en el 3', el Bradford se quedó con 10 en el 7' y, a partir del 2-0, el City bajó el ritmo: 8 córners (7-1). El Bolonia rotó, Orsolini acabó en el hospital y el Palermo tuvo más balón y más ocasiones (xG 3,00 contra 1,57), pero el partido se jugó por dentro: 4 córners (1-3) con 30 remates. Los checks decían bien `copa_con_rotacion: true`, pero la regla 6 solo frenaba los goles. Con el once cambiado y un rival de otra categoría, la media de córners de la liga no vale. Además, las dos sencillas iban por debajo de lo que daba la cuota (68 % frente a 74 % y 72 % frente a 78 %): con mi propia cuenta eran peores que la casa. Haré: en copa con rotación, solo gana o gana o empate o nada; en un partido muy desigual (favorito a 1,20 o menos), «más córners» del partido solo con la línea 2 o más por debajo de la del mercado; y una sencilla solo si prob ≥ 1/cuota.
- 2026-12-13 · ars-bou y 09/12 rcl-bod-es (menos córners de un equipo; el favorito marcó pronto y el pequeño salió a por el partido) → REGLA DURA 18.
- 2026-12-13 · atm-val (menos de 3,5, 2-2): los 4 goles en la primera parte, uno en propia y otro de falta tocada en la barrera (en parte mala suerte). Pero el Atlético venía de dos jornadas sin ganar y el Valencia le hizo daño a la contra (Sadiq, Danjuma). Con eve-ful (06/12, 2-2), «menos de 3,5» falla cuando el favorito llega en mala racha y tiene que ir a por el partido. Pista: con favorito en casa que lleva 2 o más sin ganar, no «menos de 3,5»; mejor su victoria o «gana o empate».
- 2026-12-12 · liv-lee, 11/12 elc-sev-es y 05/12 lev-bmg (más tarjetas sin dos equipos que se peguen) → REGLA DURA 17. Tarjetas ya está fuera de la lista (regla 21).
- 2026-12-11 · hsv-s04 y 27/11 wer-bmg (gana o empate de un favorito con 3 o más bajas) → REGLA DURA 16; ampliada el 20/12 con la 24 (cuenta las bajas del equipo al que se apuesta).
- 2026-12-11 · elc-sev-es (tarjetas con árbitro medido solo de 4 partidos): tarjetas ya está fuera de la lista (regla 21).
- 2026-12-10 · get-esc y 15/11 irl-kos (menos goles con un equipo obligado a ganar) → REGLA DURA 11. Los goles de un equipo contra rivales de otro nivel no sirven para medirlo contra uno muy flojo.
- 2026-12-10 · Cuotas de 1,11-1,21 al 74-78 % (az-stu más de 1,5, 1-0; hea-bor más de 1,5, 1-0; bou-plz Bournemouth gana, 2-3): 3 de los 4 fallos del día, las tres con cuota baja y dos ESTIMADAS. El AZ se quedó con 10 en el 51' y marcó en el 82' (en parte mala suerte). El Hearts, con muchas bajas (lo puse en el riesgo) y 14 partidos europeos sin ganar, solo marcó en el 90+3. El Bournemouth tuvo el 65 % del balón y 20 remates, y el Plzeň le hizo 3 (→ REGLA DURA 12, con la lección del 05/12). Desde el 11/12 la regla 1 (cuota mínima 1,25) ya deja fuera estos picks. Haré: un equipo en crisis de resultados o con muchas bajas no aporta su parte a "más de 1,5", aunque su rival sea flojo.
- 2026-12-09 + 11-28 · Betis sin Lo Celso (bet-com más de 1,5, 0-0; bet-com-es más de 6,5 remates a puerta, salieron 3; bet-ray más de 2,5, 0-1): el 09/12 al Betis le faltaba Lo Celso y al Como, Kean (los dos en el riesgo) y lo publiqué al 80 % y en "la segura". El Betis hizo 0 remates a puerta y el Como 3; los dos con 12 puntos y jugándose el top 8, partido de miedo a perder. Es la misma lección del 28/11 (Betis sin Lo Celso ni Ceballos: 0-1 con el Rayo). Usé la racha de goles de la temporada, hecha con otro once. Haré: si a los DOS equipos les falta su creador o su 9 titular, ni "más de 1,5" ni remates a puerta del partido; si solo a uno, como mucho al 70 % y nunca en "la segura". Un duelo directo entre dos igualados a puntos que se juegan algo pide "menos", no "más". Las bajas de creadores cuentan igual que las de delanteros (24/11) y la regla de los últimos 3 partidos de los dos (25/11) se mira antes de publicar.
- 2026-12-06 · ath-rma (Mbappé 1 o más remates a puerta, salió de suplente con molestias y no remató entre palos) y scp-mar-es (04/12) → REGLA DURA 4: un jugador que entra en el 70' cuenta como fallo, no como nulo.
- 2026-12-05/09 · Favorito local que domina y pierde (bou-hul 0-2, rcl-hav 0-1) → REGLA DURA 12. Córners del favorito que gana cómodo (bar-cel-es 2, tot-ars-es 3, rcl-bod-es) → REGLA DURA 25 (20/12). El que va por detrás o empatado saca muchos (vfb-lil 9-3 tras el 0-1 del 3').
- 2026-12-05/06 · Tarjetas (lev-bmg, ray-lev-es, tro-lyo-es, atm-bet-es) → REGLAS DURAS 3 y 17; tarjetas ya está fuera de la lista (regla 21).
- 2026-12-04/09 · Cuotas < 1,30 por debajo del 80 % (09/12: liv-por Liverpool o empate 1-2 y vfb-lil-es más de 1,5 0-1; 06/12: new-sun Newcastle o empate 0-1, om-nic más de 1,5 1-0, eve-ful menos de 3,5 2-2; 04/12: ala-esp 2-2, bol-rom 1-0): el 06/12, 10 de los 15 picks iban a cuota < 1,30 con menos del 80 % y la regla volvió a saltarse; de ahí salieron 3 de los 5 fallos. El Newcastle perdió un derbi contra un Sunderland que lleva 12 partidos de Premier sin perder con él (roja a Dedic en el 45+, penalti); lo escribí en el riesgo. El Everton-Fulham fue abierto (22 remates del Everton, 37 centros, 4,2 de xG entre los dos): "dos equipos sin gol" no vale si al local le faltan dos defensas. El 1-0 del OM llegó en el 90+4. En Bolonia la Roma, con el martes de Champions, dejó a Malen en el banquillo; luego falló un penalti y Skorupski lo paró todo (eso, mala suerte), pero el favorito visitante que rota ya estaba en la lección del 14/11. En Vitoria el 2-2 llegó con un penalti en el 90+4 tras una roja (mala suerte), con un árbitro muy tarjetero que pita penaltis. Haré: la regla de cuota < 1,30 solo con 80 % o más es un filtro DURO: antes de publicar, repaso pick a pick cuota y probabilidad; si no pasa, fuera, aunque salgan 5 picks. En un derbi con racha larga del pequeño, nada a < 1,30. Favorito visitante que rota antes de Champions: ni su doble oportunidad a cuota < 1,30. El 09/12 salió 7 de 9, pero 6 de los 9 picks iban a cuota de 1,08-1,23 y dos de ellos al 74-76 % (pasaron, pero el filtro se volvió a saltar). El Liverpool dominó (21 remates, 1-0 en el 60') y el Oporto, líder en Portugal con 12 puntos de ventaja, le marcó dos contras en el 80' y el 89'; el Liverpool venía de perder 3-0 y sin Gakpo (en el riesgo). En Stuttgart el Lille marcó en el 3' y el Stuttgart, en crisis (tres derrotas seguidas), hizo 0 remates a puerta: más de 1,5 al 72 % a 1,12 no debía entrar ni en la soñadora. Haré: el 80 % tiene que ser honesto; si el rival llega en racha (líder de su liga, gana sus últimos europeos) y el favorito viene de perder, tope del 75 % y fuera de < 1,30. El filtro vale también para las especiales de la soñadora.
- 2026-11-24 + 12-04 · Favorito sin su 9 ni atacantes (bod-las 1-0, com-aek 1-0, bay-pad-cl 1-0) → REGLA DURA 5: sin delanteros no hay "más de 2,5" ni "más de 1,5" barato; mejor sus remates a puerta (el Bayern sin Kane sí sacó 6-8).
- 2026-12-01 · Copa con rotaciones (int-gen Inter más de 1,5, 1-0; gim-ala más de 2,5, 0-2): los dos fallos del día fueron goles del favorito en copa con el once cambiado. El Inter, sin Thuram ni Çalhanoğlu, marcó en el 33' (Pavard, de cabeza) y no volvió a hacer daño; usé el 4-0 de tres días antes, con otro once. El Alavés rotó (Mariano, Denis) y ganó 0-2 sin forzar; el rival de cuarta categoría no marcó. Lo escribí en los dos riesgos. Haré: en copa, si el favorito rota (3 o más cambios o falta su delantero o creador titular), no juego sus goles ni "más de 2,5"; como mucho "favorito gana" o "gana o empate". Los datos de un partido reciente solo valen con el mismo once.
- 2026-11-28 · ang-rcl (Angers menos de 1,5, 2-5): el equipo flojo marcó 2. Al Lens le faltaban dos defensas (Nawrocki y Aguilar) y venía de jugar el miércoles; lo puse en el riesgo. El partido se rompió y hubo 7 goles. Goles por equipo va 10 de 14 y pierde dinero (-5 %). Haré: "menos goles del equipo flojo" solo si la defensa del favorito está completa; con 2 o más defensas fuera, no se publica. Y con cuota ESTIMADA, nunca en "la segura".
- 2026-11-26 + 12-02 · Goles por equipo (plz-ben 4-0, fer-cel 0-0, esc-cop 2-0 con "más de 1,5 del equipo"; mci-lee, Leeds marca, 2-0): todos con cuota ESTIMADA. Me fié de rachas ("2 o más en todos sus partidos", el 4-1 del Leeds a un Chelsea en crisis). El Benfica era favorito visitante contra un Plzeň que necesitaba puntuar; el Leeds hizo 1 remate a puerta. Es el mercado grande que más pierde. Haré: "más de 1,5 del equipo" solo con favorito LOCAL y como mucho al 65 % si la cuota es estimada; "marca el visitante" contra un grande solo con cuota real y si ha marcado fuera a equipos de arriba; con cuota estimada, goles por equipo no va en combinadas ni dobles, y como mucho uno en "la segura".
- 2026-11-25 · "Más de 2,5" a cuota 1,26 en Champions (atm-vik 2-0 e int-stu 2-0): los dos con favorito que gana 2-0 y el rival sin marcar. El Atlético marcó 2 en 24 minutos y bajó el ritmo (segunda parte sin nada); en Champions ninguno de sus partidos había pasado de 2 goles y lo escribí en el riesgo. El Inter llevaba 2 victorias seguidas sin encajar y yo usé datos viejos ("marca y encaja"). Las cuotas < 1,30 ya van 21 picks y -11 % de neto: ya no es solo pista. Haré: no publico picks a cuota < 1,30 salvo que diga 80 % o más. Y "más de 2,5" solo si los partidos recientes de los DOS equipos (últimos 3) pasan de 2 goles; si el favorito no encaja o sus partidos se quedan cortos, mejor "favorito gana" o "más de 1,5".
- 2026-11-24/29 · Ambos marcan (gal-avl, fey-por, hof-aug: 4 de 8, −17 %): fuera de la lista (regla 21).
- 2026-11-22 + 27 · Bajas del favorito (juv-ven, om-lem y wer-bmg 3-3, 3 fallos): el 27/11 el Werder jugaba sin Stage, Topp, Musah, Agu ni N'Diaye (5 titulares) y perdía 1-3 con el colista; empató en el 90+2. Lo jugué porque la cuota era 1,60 y la regla decía "1,40 o menos". La regla se queda corta. Bundesliga va 2 de 6.
  Lo anterior: en los dos ya sabía las bajas y jugué igual. La Juve sin Yildiz, Thuram, Locatelli ni Kalulu fue lenta: 0-0 al descanso, 59 % de posesión y pocas llegadas; luego marcó 4 en 18 minutos y bajó el ritmo. Solo 7 córners (5-2). El Marsella sin Emerson, Cornelius y con Højbjerg tocado ganaba 2-0 y encajó 3 (el Le Mans remató más y tuvo más xG). Haré: si al favorito le faltan 3 o más titulares (en ataque para córners; en defensa para su victoria), no juego "más córners" ni su victoria seca, sea cual sea la cuota (desde el 27/11). Como mucho, "gana o empate" o nada. Y un pick con valor negativo en la casa no entra en ninguna combinada. Va con la lección del hándicap (bay-koe).
- 2026-11-21 · bmg-bvb (Más de 2,5, 0-1): lo elegí porque "el derbi suele tener goles", pero el Gladbach era colista, con 4 puntos y sin ganar en casa. Un colista que apenas marca no aporta su parte al "más". Haré: nunca juego goles por la fama de un partido; miro los goles reales de los dos esta temporada. Si uno de los dos casi no marca, "menos de 3,5" o el favorito gana, no "más de 2,5". (sge-tsg 1-0 fue mala suerte: dos penaltis fallados).
- 2026-11-21/12-12 · Empate no válido (3 aciertos, 3 fallos y 5 nulos; −29 %): fuera de la lista (regla 21). Si el empate parece probable, no es partido de ganador: córners o remates del favorito.
- 2026-11-20/12-09 · Mercados nuevos: córners (más) y remates a puerta del equipo fueron los mejores, también en las especiales de la soñadora; varias salieron justas (Como 5 con 4,5; Juve 5 a puerta con 4,5). Con un favorito que marca pronto y baja el ritmo, la línea de remates a puerta va justa: mejor 0,5-1 por debajo de lo que espero. Jugador y tarjetas, fuera (regla 21).
- 2026-11-15/17 · Última jornada y motivación (fro-mda 1-0, est-bul 2-1, ger-ned 5-0, irl-kos menos de 2,5 3-0, pol-swe más de 2,5 1-1): los goles fueron 4 de 8. Irlanda tenía que ganar en casa y Kosovo se conformaba: penaltis, roja y 3-0. Polonia-Suecia, sin nada en juego, se quedó en 1-1. Haré: si el local está obligado a ganar, no juego "menos de 2,5" (el "menos" pide que ninguno tenga que salir; va con cyp-mne); sin nada en juego, no "más de 2,5" (como mucho "más de 1,5"); en la última jornada, goles solo si el contexto empuja hacia ese lado, nunca solo por la racha, y no más del 65 %. También: cyp-mne (menos de 2,5, 1-4): un equipo ya clasificado juega suelto, no es motivo para "menos". ger-ned (ambos marcan, 5-0): si el favorito en casa necesita golear, nada de "ambos marcan".
- 2026-11-16/28 · Hándicap -1,5 (rma-ala 1-2, bay-koe 1-1, ltu-lie 2-1: 3 de 6, -25 %) → REGLA DURA 8: un gol tempranero del rival lo tumba aunque el favorito venga en racha.
- 2026-11-14 · rou-pol (Polonia o empate, 2-1) + 2026-11-12 · ita-fra (Francia o empate, 3-1): dos fallos iguales. Favorito visitante en doble oportunidad contra un local que se juega algo (Rumanía evitaba el descenso; Italia, el pase). Polonia ya había perdido sus dos partidos fuera. Haré: con favorito visitante, no paso del 70 % si pierde fuera o el local necesita puntuar; en ese caso, mejor un mercado de goles. La doble oportunidad va 6 de 8 con neto negativo (pista, poca muestra). Y contra un equipo especialista en empatar (svk-fro 13/11, 2-2), mejor "más de 1,5" que el 1X2 seco.

## Números
<!-- STATS -->
_Actualizado con 227 picks cerrados (de 2026-11-12 a 2026-12-19)._

**Total:** 163 de 227 (72% real frente a 70% que dije y 75% que daba la cuota).

**Cómo leer «% que daba la cuota»:** es 1/cuota, lo que la casa cree (con su margen dentro). Un grupo solo es bueno de verdad si su «% real» queda POR ENCIMA de esa columna con 20 picks o más; si queda por debajo, la casa sabe más que nosotros en ese grupo y pierde dinero aunque acierte mucho.

### Picks jugados (dobles hasta el 14/12, sencillas desde el 15/12) frente a sueltos (solo días con apuestas)
| Grupo | Picks | Aciertos | % real | % que dije | % que daba la cuota | Neto a 1 u por pick |
|---|---|---|---|---|---|---|
| dentro de un doble | 120 | 81 | 68% | 71% | 77% | -15.20 u (-13%) |
| suelto | 58 | 44 | 76% | 67% | 73% | +1.96 u (+3%) |
| en una sencilla | 2 | 0 | 0% | 70% | 76% | -2.00 u (-100%) |

### Por semana
| Grupo | Picks | Aciertos | % real | % que dije | % que daba la cuota | Neto a 1 u por pick |
|---|---|---|---|---|---|---|
| semana del 09/11 | 34 | 30 | 88% | 70% | 71% | +9.23 u (+27%) |
| semana del 16/11 | 39 | 26 | 67% | 66% | 71% | -2.04 u (-5%) |
| semana del 23/11 | 38 | 22 | 58% | 66% | 71% | -7.04 u (-19%) |
| semana del 30/11 | 55 | 41 | 75% | 72% | 80% | -3.45 u (-6%) |
| semana del 07/12 | 49 | 37 | 76% | 74% | 80% | -2.39 u (-5%) |
| semana del 14/12 | 12 | 7 | 58% | 69% | 76% | -2.73 u (-23%) |

### Por mercado
| Grupo | Picks | Aciertos | % real | % que dije | % que daba la cuota | Neto a 1 u por pick |
|---|---|---|---|---|---|---|
| Goles totales | 76 | 53 | 70% | 70% | 75% | -4.30 u (-6%) |
| Doble oportunidad | 42 | 34 | 81% | 73% | 79% | +1.57 u (+4%) |
| 1X2 | 35 | 28 | 80% | 69% | 76% | +2.34 u (+7%) |
| Goles por equipo | 19 | 13 | 68% | 69% | 75% | -1.82 u (-10%) |
| Córners | 14 | 10 | 71% | 66% | 72% | -0.12 u (-1%) |
| Ambos marcan | 9 | 5 | 56% | 61% | 63% | -0.90 u (-10%) |
| Remates a puerta (equipo) | 8 | 8 | 100% | 74% | 81% | +1.88 u (+24%) |
| Empate no válido | 6 | 3 | 50% | 67% | 73% | -1.74 u (-29%) |
| Handicap | 6 | 3 | 50% | 66% | 68% | -1.52 u (-25%) |
| Tarjetas | 5 | 2 | 40% | 67% | 74% | -2.30 u (-46%) |
| Córners por equipo | 5 | 3 | 60% | 69% | 75% | -1.00 u (-20%) |
| Remates a puerta (jugador) | 1 | 0 | 0% | 80% | 88% | -1.00 u (-100%) |
| Hándicap de córners | 1 | 1 | 100% | 70% | 67% | +0.49 u (+49%) |

### Por cuota
| Grupo | Picks | Aciertos | % real | % que dije | % que daba la cuota | Neto a 1 u por pick |
|---|---|---|---|---|---|---|
| < 1,30 | 85 | 63 | 74% | 75% | 84% | -10.15 u (-12%) |
| 1,30 – 1,49 | 101 | 72 | 71% | 68% | 73% | -1.74 u (-2%) |
| 1,50 – 1,79 | 38 | 25 | 66% | 62% | 64% | +1.02 u (+3%) |
| ≥ 1,80 | 3 | 3 | 100% | 56% | 55% | +2.45 u (+82%) |

### Calibración: por probabilidad que dije
| Grupo | Picks | Aciertos | % real | % que dije | % que daba la cuota | Neto a 1 u por pick |
|---|---|---|---|---|---|---|
| < 60 % | 8 | 6 | 75% | 57% | 59% | +2.28 u (+29%) |
| 60 – 69 % | 95 | 70 | 74% | 65% | 69% | +5.66 u (+6%) |
| 70 – 79 % | 106 | 72 | 68% | 73% | 79% | -15.47 u (-15%) |
| ≥ 80 % | 18 | 15 | 83% | 81% | 88% | -0.89 u (-5%) |

### Por competición
| Grupo | Picks | Aciertos | % real | % que dije | % que daba la cuota | Neto a 1 u por pick |
|---|---|---|---|---|---|---|
| Champions League | 33 | 24 | 73% | 72% | 79% | -2.35 u (-7%) |
| Premier League | 27 | 17 | 63% | 69% | 76% | -4.47 u (-17%) |
| LaLiga | 26 | 18 | 69% | 70% | 76% | -2.40 u (-9%) |
| Serie A | 25 | 22 | 88% | 69% | 77% | +3.89 u (+16%) |
| Bundesliga | 19 | 12 | 63% | 70% | 76% | -3.44 u (-18%) |
| Nations League C | 16 | 12 | 75% | 69% | 69% | +1.72 u (+11%) |
| Nations League A | 16 | 14 | 88% | 68% | 70% | +4.26 u (+27%) |
| Europa League | 15 | 11 | 73% | 74% | 80% | -1.15 u (-8%) |
| Nations League B | 13 | 10 | 77% | 67% | 69% | +1.70 u (+13%) |
| Ligue 1 | 11 | 6 | 55% | 72% | 79% | -3.46 u (-31%) |
| Conference League | 8 | 4 | 50% | 70% | 75% | -2.39 u (-30%) |
| Copa del Rey | 6 | 5 | 83% | 64% | 69% | +1.12 u (+19%) |
| Nations League D | 4 | 3 | 75% | 67% | 67% | +0.45 u (+11%) |
| Coppa Italia | 3 | 1 | 33% | 70% | 76% | -1.75 u (-58%) |
| DFB-Pokal | 2 | 2 | 100% | 68% | 77% | +0.61 u (+31%) |
| Copa de la Liga | 1 | 0 | 0% | 68% | 74% | -1.00 u (-100%) |
| Süper Lig | 1 | 1 | 100% | 77% | 87% | +0.15 u (+15%) |
| Primeira Liga | 1 | 1 | 100% | 80% | 92% | +0.09 u (+9%) |

### Combinadas (1 u a cada una)
| Tipo | Ganadas | Perdidas | Neto |
|---|---|---|---|
| dobles | 27 | 35 | -19.12 u |
| equilibrada | 8 | 17 | +0.38 u |
| otras | 2 | 7 | -2.99 u |
| segura | 9 | 15 | -5.82 u |
| sonadora | 1 | 20 | -17.30 u |
| sonadora de dobles | 1 | 18 | -16.13 u |

### Dobles y crear apuesta por confianza (desde el 12/12/2026; con menos de 20 no demuestra nada)
| Tipo | Ganadas | Perdidas | Neto a 1 u |
|---|---|---|---|
| doble · alta | 0 | 1 | -1.00 u |
| doble · media | 3 | 3 | -1.51 u |
<!-- /STATS -->
