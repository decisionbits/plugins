---
estado: borrador
actualizado: AAAA-MM-DD
aportacion: "[Lo que este documento aporta, en una frase]"
basado_en: []
---

# Configuración de plataforma y repositorios

Lo imprescindible para que cada cambio se pueda rastrear y nadie libere directo a la rama principal. La mantiene quien administra y la comprueba quien acepta al montar el proyecto y cada vez que algo de esto cambia. Dos proyectos que comparten plataforma apuntan al mismo archivo, y lo mantiene el proyecto donde vive.

En cada estado: `cumple · AAAA-MM-DD`, `no cumple · AAAA-MM-DD`, `no aplica` o `excepción`. El porqué de un `no aplica` y la decisión de una `excepción` van en una nota debajo de su tabla.

## Plataforma

| # | Qué se cumple | Cómo se comprueba | Estado |
|---|---|---|---|
| PL1 | GitHub es de la empresa, pide verificación en dos pasos y su plan permite reglas en repositorios privados | En GitHub, la organización → Settings → Authentication security y Billing | |
| PL2 | Dos personas pueden administrar GitHub | En GitHub, la organización → People → filtro Owners | |
| PL3 | El dominio y la nube están a nombre de la empresa | El titular en el registrador y en la facturación de la nube | |
| PL4 | Hay un entorno de Release separado de Prod | Los entornos de la nube; con `no aplica`, la verificación corre sobre una vista previa o en local | |
| PL5 | Los secretos viven en un gestor de secretos, nunca en el código | El gestor tiene las claves | |
| PL6 | La base de datos se respalda sola y la restauración se ha probado | Los respaldos de la nube y la fecha de la última prueba | |
| PL7 | Si Prod se cae, avisa a una persona | El servicio de monitoreo y a quién avisa | |

## Repositorios
Una columna por repositorio de la línea «Repositorios:».

| # | Qué se cumple | Cómo se comprueba | [organización/repositorio] |
|---|---|---|---|
| R1 | Nada llega a la rama principal sin pull request, se une con squash y nadie se salta la regla | En GitHub, el repositorio → Settings → Rules: la regla de la rama principal, sin excepciones; en General, solo squash | |
| R2 | Las pruebas pasan antes de unir, también las de aceptación de las piezas activas; las pruebas de una pieza van en su pull request como primer commit, en borrador tienen que fallar y, listo para revisión, la pieza está en la lista; lo une quien acepta | En la regla de la rama principal, la suite de «Cómo se prueba», que deja fuera la carpeta de aceptación, y el check «pruebas de aceptación» (`.github/workflows/pruebas-aceptacion.yml`, con su carpeta, su lista y su corredor puestos, y el corredor sin leer configuración de fuera de la carpeta, que un pull request de código podría cambiar: con pytest, el paso de la plantilla con `PYTEST_DISABLE_PLUGIN_AUTOLOAD`, `PYTEST_ADDOPTS` y `PYTEST_PLUGINS`; con Vitest, solo la configuración de `CONFIG`, dentro de la carpeta; con un corredor propio, quien acepta revisa qué lee de fuera) son obligatorios; si quien acepta no es quien construye y tiene cuenta, un `CODEOWNERS` le pone en la carpeta y en el kit (el `CLAUDE.md`, los workflows, el corredor propio si lo hay y la configuración del repositorio: `CODEOWNERS` y `.github/dependabot.yml` o `.yaml`) (la lista no: cada pieza se añade en su propio pull request, y una pieza sale de ella solo con sus pruebas, con su pull request de escenarios o con su reversión), con la revisión de propietarios obligatoria. Con Vitest, cambiar la versión de Vitest, de lo que carga `CONFIG` o de Node (`.nvmrc`) es una dependencia nueva (regla 6 del `CLAUDE.md`). | |
| R3 | Ningún secreto entra en el código | En la regla de la rama principal, el control de secretos es obligatorio | |
| R4 | La base de datos cambia solo con migraciones nuevas, y una unida no se edita | Quien revisa el pull request; sin base de datos, `no aplica` | |
| R5 | A Prod solo llega lo que unió quien acepta (o el release que publicó): ese es el sí | Quién tiene permiso de unir a la rama principal y de publicar releases | |
| R6 | Cada pull request empieza por las piezas que lleva («P01 · …», «P01 + P02 · …»), o por «Escenarios · » y la pieza cuando sus pruebas van aparte; los cambios del kit (el `CLAUDE.md`, los workflows, el corredor propio, `CODEOWNERS`, `.github/dependabot.yml`) van con el código, sin título propio; una reversión, con el título que le da GitHub; los de bots, con el suyo | Los pull requests unidos desde la última auditoría (`audit.py`) | |
| R7 | El `CLAUDE.md` existe y tiene las reglas de la plantilla del kit | El archivo | |
| R8 | Las alertas de dependencias están encendidas | En GitHub, el repositorio → Settings → Advanced Security: Dependabot alerts | |
| R9 | El escaneo de secretos con protección al subir está encendido, donde el plan de GitHub lo da | En el mismo sitio: Secret scanning y Push protection; sin ellos en el plan, `no aplica` | |
| R10 | Con dos o más personas, Claude trabaja con una credencial propia que no puede unir, aprobar ni cambiar reglas | Los permisos de esa credencial en la organización y en la regla de la rama principal; con una persona, `no aplica` | |
| R11 | Con dos o más personas, los secretos de Prod viven en un entorno que solo usa la rama principal | En GitHub, el repositorio → Settings → Environments: el de Prod, limitado a la rama principal; con una persona, `no aplica` | |

R8 a R11 se comprueban a mano: la auditoría (`audit.py`) no las mira y las lista entre lo que no ve.

**El kit entero** se monta en este orden, y no a medias: la apertura de sesión dice lo que le falta a cada repositorio hasta que lo tenga.
1. Qué se construye: el diseño y sus prototipos, que aprueba quien acepta.
2. Cómo se construye: la arquitectura, que se genera del diseño y no se edita a mano.
3. Los roles, en la sección «Desarrollo» del `proyecto.md`: la sección ya existe desde que se creó el proyecto, y aquí se completan sus roles.
4. La plataforma y cada repositorio, que prepara quien administra antes de construir nada: esta configuración; en cada repositorio, un pull request con el `CLAUDE.md`, el control (`.github/workflows/pruebas-aceptacion.yml`, con su `CORREDOR`) y, si lo hay, el corredor propio; y la regla de la rama principal, con el check «pruebas de aceptación» obligatorio (R1 y R2). Mientras no exista la carpeta de aceptación, el check pasa.
5. El plan por fases, que aprueba quien acepta.
6. Los escenarios de las primeras piezas; con el código ya construido, los de las piezas que ya existen, que entran pasando (skill `development`).

Después, un cambio al kit (como dice R6) va con el código en el pull request que lo necesita, y lo une quien acepta: en su pull request corre ya la versión cambiada del control, así que lo mira quien une. La auditoría (`audit.py`) se pide cuando cambia la plataforma o cuando quien acepta quiere comprobarla; no tiene calendario.

## Verificación
Dónde se prueba la aplicación antes del sí, y qué pasa al darlo (decisiones tecnologia/metodologia-desarrollo#2026-11-19-8 y decisionbits-product/plugin#2026-12-06-8). El tablero muestra las dos primeras filas en los pasos 5 y 6 de «Cómo se trabaja».

| | |
|---|---|
| Dónde corre | [Release; sin Release, la aplicación levantada desde el commit unido, con su comando; si unir publica, la candidata instalada en una raíz o un entorno de prueba] |
| Al unir | [Qué pasa cuando quien acepta une: «se publica sola»; «la despliega después [quién]»; o «pasa por la revisión de la tienda, y la envía [quién]». Con varios repositorios que publican distinto, uno por uno: «web: …; app: …»] |
| Cuentas de prueba | [cuáles, y quién las da] |
| Datos de prueba | [de dónde salen, nunca de clientes] |
| Tipo de producto | [web, API, plugin u otro; con varios repositorios, uno por uno en la misma celda («web: …; api: …»)] |

## Cómo se trabaja
Los ocho pasos del método (decisionbits-product/method#2026-12-08-2 y -3): quién responde de cada uno y con qué fuerza lo sostiene el kit. «Bloquea» es un check o una regla que impide seguir; «Guía» es lo que el kit pide y comprueba quien revisa; «La declara la organización» es lo que el kit no puede ver y el proyecto dice cómo lo hace. «Responde» nombra los roles de la sección «Desarrollo» del `proyecto.md`, nunca personas.

El kit pone las cuatro primeras columnas, que no se cambian; el proyecto llena «Cómo se hace» y «Estado». Una celda sin llenar, todavía entre corchetes, se lee «sin declarar», que no es lo mismo que «no aplica». «Estado» lleva `declarado · AAAA-MM-DD` o `no aplica · <motivo>`, con el motivo en la misma celda. Ninguna celda lleva «|» ni saltos de línea. En el paso 5, «Cómo se hace» lleva dos valores fijos, separados por «; »: «Revisa: el kit» o «Revisa: Claude Ship» (nunca los dos), y «Approve: no se usa» o «Approve: solo comenta» (decisionbits-product/method#2026-12-08-6). Un producto construido sobre un modelo puede añadir después un tercer valor, «Evals: <cuándo corren y si bloquean>» (decisionbits-product/method#2026-12-09). Si nombra entre comillas invertidas la carpeta de su resumen («Evals: `tests/evals` corren antes del sí; no bloquean»), el seguimiento los cuenta y el tablero los muestra en «5 · Evals».

| # | Paso | Responde | Fuerza | Cómo se hace | Estado |
|---|---|---|---|---|---|
| 1 | Contexto y alcance | Acepta | Guía | [la raíz de la organización, que abre cada sesión, y dónde están el alcance y las personas: el `proyecto.md`] | [declarado · AAAA-MM-DD, o no aplica · motivo] |
| 2 | Diseño aprobado, con cómo se probará | Acepta | Guía | [el diseño y sus prototipos, con cómo se probará el producto] | [declarado · AAAA-MM-DD, o no aplica · motivo] |
| 3 | Plan por fases y piezas | Construye; aprueba Acepta | Guía; la auditoría comprueba la puesta en marcha | [el plan y quién lo aprueba] | [declarado · AAAA-MM-DD, o no aplica · motivo] |
| 4 | Construcción con pruebas automáticas | Construye | Bloquea: el check obligatorio «pruebas de aceptación» | [la suite, el control y la regla de la rama principal] | [declarado · AAAA-MM-DD, o no aplica · motivo] |
| 5 | Verificación independiente | Un revisor y un modelo que no construyó | Bloquea que la línea de revisión («Review:» o «Revisión:») esté; guía el resto | [Revisa: el kit o Revisa: Claude Ship; Approve: no se usa o Approve: solo comenta] | [declarado · AAAA-MM-DD, o no aplica · motivo] |
| 6 | Aprobación y liberación | Acepta; despliega Administra | Bloquea con dos o más personas; con una, descansa en su acto | [quién une y qué pasa al unir, como dice «Al unir»] | [declarado · AAAA-MM-DD, o no aplica · motivo] |
| 7 | Operación, monitoreo y mantenimiento | La organización | La declara la organización | [quién se entera si Prod falla y quién mantiene] | [declarado · AAAA-MM-DD, o no aplica · motivo] |
| 8 | Validación | Acepta | La declara la organización; el kit pide la nota en el pull request | [cómo usa quien acepta lo entregado antes del sí de la fase] | [declarado · AAAA-MM-DD, o no aplica · motivo] |

## Huecos aceptados
Lo que el proyecto no puede verificar y acepta por un tiempo (decisionbits-product/method#2026-12-08-5): un fallo de una vez bloquea; un hueco del proyecto se acepta una vez, con lo que lo cubre mientras tanto y una fecha en que vence. Cada hueco lleva un identificador H1, H2…, nunca el de una fila de arriba («R…» o «PL…»). «Vence» es una fecha AAAA-MM-DD; «Lo aceptó» es la persona o la decisión. La fila de ejemplo, entre corchetes, se lee como ningún hueco. Cuántas veces «no se pudo verificar» no se cuenta aquí: lo da el seguimiento.

| # | Hueco | Qué lo cubre | Vence | Lo aceptó |
|---|---|---|---|---|
| [H1] | [qué no se puede verificar] | [qué lo cubre mientras tanto] | [AAAA-MM-DD] | [Nombre Apellido, o la decisión] |

## Pruebas
Cuánto pueden costar las pruebas y con qué cautela llega algo a Prod (kit 2.4, decisionbits-product/plugin#2026-12-16). Las tres filas llevan su valor por defecto; el proyecto lo cambia con una decisión. «Etapa» es `construcción` mientras no haya usuarios en Prod, y `producción` desde entonces: en las dos etapas solo se despliega un commit de main en verde, y en producción, además, con una prueba de humo después de desplegar, y cada incidente deja una prueba esencial que lo habría detectado. «Presupuesto de pruebas» es lo que la auditoría de la configuración compara con lo que midió en GitHub Actions: los minutos de cada corrida en borrador, la espera desde que el pull request se marca listo hasta que el control de aceptación está en verde en su último commit, y los minutos estimados de cada pull request unido; la corrida de main de su commit de unión se mide aparte y no cuenta en esos 60. Pasarse no bloquea nada: la auditoría lo avisa y, si se repite, propone qué cambiar. «Modo de pruebas» es `normal`, y cambia solo con una decisión que lo diga.

| | |
|---|---|
| Etapa | construcción |
| Presupuesto de pruebas | borrador 4 min por corrida; de listo a verde 10 min; 60 min por pull request unido |
| Modo de pruebas | normal |
