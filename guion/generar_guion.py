"""Genera el guion y la guía de preguntas de la exposición."""
from pathlib import Path
from xml.sax.saxutils import escape
import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
SALIDA = ROOT / 'output' / 'pdf' / 'Guion_y_preguntas_tsunami.pdf'
fonts = Path(r'C:\Windows\Fonts')
if not (fonts / 'arial.ttf').exists() or not (fonts / 'arialbd.ttf').exists():
    fonts = Path(reportlab.__file__).resolve().parent / 'fonts'
    normal, bold = fonts / 'Vera.ttf', fonts / 'VeraBd.ttf'
else:
    normal, bold = fonts / 'arial.ttf', fonts / 'arialbd.ttf'
pdfmetrics.registerFont(TTFont('ArialLocal', str(normal)))
pdfmetrics.registerFont(TTFont('ArialLocal-Bold', str(bold)))
pdfmetrics.registerFontFamily('ArialLocal', normal='ArialLocal', bold='ArialLocal-Bold', italic='ArialLocal', boldItalic='ArialLocal-Bold')
VINO = colors.HexColor('#6f1835')
TEXTO = colors.HexColor('#20212b')
GRIS = colors.HexColor('#58616e')
SUAVE = colors.HexColor('#f6edf0')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='TituloGuion', fontName='ArialLocal-Bold', fontSize=23, leading=28, textColor=VINO, spaceAfter=12))
styles.add(ParagraphStyle(name='SubGuion', fontName='ArialLocal', fontSize=11, leading=16, textColor=GRIS, spaceAfter=10))
styles.add(ParagraphStyle(name='SeccionGuion', fontName='ArialLocal-Bold', fontSize=16, leading=20, textColor=VINO, spaceBefore=7, spaceAfter=9, keepWithNext=True))
styles.add(ParagraphStyle(name='BloqueGuion', fontName='ArialLocal-Bold', fontSize=11.5, leading=15, textColor=VINO, spaceBefore=10, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name='CuerpoGuion', fontName='ArialLocal', fontSize=10.2, leading=15, textColor=TEXTO, spaceAfter=8, splitLongWords=True))
styles.add(ParagraphStyle(name='NotaGuion', fontName='ArialLocal', fontSize=9.2, leading=13, textColor=GRIS, spaceAfter=7))
styles.add(ParagraphStyle(name='PreguntaGuion', fontName='ArialLocal-Bold', fontSize=10.5, leading=14, textColor=VINO, spaceBefore=8, spaceAfter=4, keepWithNext=True))
styles.add(ParagraphStyle(name='TablaGuion', fontName='ArialLocal', fontSize=9, leading=12, textColor=TEXTO))

guion = [
('EDUARDO', 'Diapositiva 1 - Portada', '00:00-00:15',
 'Buenos días. Somos Eduardo Achahui, Luis Medma y Jhon Quispe. Presentaremos nuestro proyecto de predicción de una marca relacionada con tsunami a partir de observaciones sísmicas.',
 'Presentar al equipo y avanzar a la siguiente lámina.'),
('EDUARDO', 'Diapositiva 2 - ¿Qué sismos requieren atención?', '00:15-01:00',
 'Un tsunami puede llegar a la costa en poco tiempo, pero no todo sismo grande lo produce. El problema es cómo priorizar los eventos que requieren atención sin ignorar los que podrían ser relevantes ni generar una cantidad excesiva de avisos. En nuestros datos de entrenamiento, solo 167 de 6.400 eventos tienen la marca positiva: aproximadamente el 2,6 por ciento. Esta marca es retrospectiva; no confirma por sí sola que ocurrió un tsunami. Nuestro prototipo es un ejercicio académico, no un sistema operativo de alerta.',
 'Señalar el 2,6 % y cerrar con el alcance real del prototipo.'),
('EDUARDO', 'Diapositiva 3 - Necesidades y requisitos verificables', '01:00-01:55',
 'Identificamos necesidades de analistas, autoridades y comunidades. Los analistas necesitan revisar eventos y entender qué significan las probabilidades; las comunidades necesitan decisiones comprensibles. Estas necesidades son propuestas a validar con los interesados. El cuaderno calcula una probabilidad, aplica un umbral y muestra los errores. Además, el modelo se puede reconstruir y comprobar. En entrenamiento fijamos una meta de recobrado de al menos 0,90; en la prueba observamos 0,833, por lo que esa meta no se alcanzó en esa evaluación. Tampoco hemos medido la eficacia con eventos reales ni si todas las variables llegan a tiempo.',
 'Señalar la fila de recobrado y la de requisitos no medidos.'),
('EDUARDO', 'Diapositiva 4 - Restricciones realistas', '01:55-03:20',
 'Priorizamos la salud y la seguridad porque una omisión podría dejar sin revisar un evento relevante y una falsa alarma podría contribuir a movilizaciones innecesarias. Son riesgos posibles, no impactos que hayamos medido. En privacidad no añadimos datos personales: el enunciado identifica la fuente como el catálogo del USGS, pero aún debemos verificar la preparación y las condiciones de uso de este CSV. Para integridad usamos versiones, semillas y huellas; una huella ayuda a detectar cambios, pero no los impide ni prueba la autenticidad de los datos. También consideramos confianza, comprensión de las comunidades y posibles diferencias regionales. En costos y recursos medimos tiempos y estimamos emisiones en un equipo, sin afirmar carbono cero ni costos operativos reales. Con ese marco, Luis explicará los datos y el método.',
 'No leer la tabla completa: agrupar restricciones y explicar la limitación de cada grupo. Ceder la palabra a Luis.'),
('LUIS', 'Diapositiva 5 - Los datos: qué encontramos', '03:20-04:05',
 'El archivo contiene 8.000 eventos y, según el enunciado original, los datos fueron proporcionados como un catálogo del USGS. Exploramos por separado los 6.400 eventos de entrenamiento. En siete variables había valores faltantes y no encontramos duplicados en las comprobaciones. Los 167 positivos de entrenamiento aparecen desde magnitud 5,5 y a menos de 70 kilómetros de profundidad. El gráfico muestra distribuciones relativas por clase, no el número total de eventos. Esta relación describe nuestro archivo: no es una ley física ni garantiza que se repita en datos nuevos.',
 'Apuntar al gráfico y aclarar que los porcentajes son de entrenamiento y que la figura presenta densidades.'),
('LUIS', 'Diapositiva 6 - Preparación y validación', '04:05-05:05',
 'Dividimos los datos en entrenamiento y prueba con semilla 42. Dentro del entrenamiento usamos cinco folds externos comunes para comparar los modelos y tres internos para las búsquedas y la elección del umbral. Conservamos doce variables originales y añadimos una interacción entre magnitud y profundidad superficial. En cada ajuste, el pipeline aprende la imputación, el recorte, el escalado y la codificación solo con la parte que le corresponde; así evitamos nuevas fugas de esos pasos. Hay una limitación importante: la primera versión ya había explorado el conjunto completo y consultado la prueba, por lo que no podemos afirmar que esta sea plenamente independiente.',
 'Recorrer la flecha de izquierda a derecha y hacer una pausa en la limitación de prueba.'),
('LUIS', 'Diapositiva 7 - Alternativas que probamos', '05:05-05:45',
 'Comparamos una referencia de prevalencia, una regla exploratoria, regresión logística, bosque aleatorio, gradient boosting y SVM calibrada. La regla es optimista porque sus cortes se habían observado en todo el conjunto. Como técnica no supervisada, usamos K-means para agrupar coordenadas de entrenamiento sin mirar la marca. Dejamos un grupo fuera cada vez para un análisis regional exploratorio. Esos grupos no son regiones administrativas y no demuestran equidad. La métrica principal fue PR-AUC, adecuada para acompañar el análisis de una clase positiva poco frecuente.',
 'Destacar que K-means es exploratorio y que la regla no es una referencia independiente.'),
('LUIS', 'Diapositiva 8 - Selección del modelo', '05:45-06:40',
 'En los cinco folds externos, la logística obtuvo una PR-AUC media de 0,712, con desviación de 0,052. Antes de comparar acordamos que otro modelo solo la reemplazaría si superaba esa media por más que esa desviación; ninguno lo hizo. Por eso elegimos la opción más simple bajo nuestra regla, no porque sea universalmente la mejor. El modelo congelado usa C igual a uno y un umbral cercano a 0,0798, elegido en entrenamiento para priorizar un recobrado de 0,90. Un objetivo interno no garantiza el mismo resultado en prueba. Ahora Jhon presentará la eficiencia y los resultados.',
 'Señalar las barras y la regla; entregar la palabra a Jhon.'),
('JHON', 'Diapositiva 9 - Eficiencia', '06:40-07:15',
 'Medimos diez ajustes y diez inferencias por modelo, con configuraciones fijas, un hilo y el mismo entrenamiento. En ese equipo, la logística tuvo una mediana de ajuste de 0,034 segundos y fue la más rápida entre las configuraciones medidas. El bosque tardó aproximadamente cuarenta veces más en ajustarse, sin superar su PR-AUC. La memoria mostrada es del proceso completo. Las emisiones son estimaciones de CodeCarbon para diez corridas, no mediciones directas ni evidencia de carbono cero.',
 'Recordar que son mediciones de un equipo y no el costo de todas las búsquedas.'),
('JHON', 'Diapositiva 10 - Evaluación final en prueba', '07:15-08:00',
 'En la evaluación final guardada había 1.600 eventos, 42 con marca positiva. El modelo detectó 35, omitió siete y clasificó como positivos otros 67 sin la marca. El recobrado fue 0,833, por debajo de la meta interna de 0,90. La precisión fue 0,343: 35 de las 102 predicciones positivas coincidieron con la marca. La PR-AUC fue 0,653. El intervalo de Wilson del recobrado va de 0,694 a 0,917: hay incertidumbre importante. Esta comparación con validación cruzada es descriptiva y la prueba ya había tenido exposición histórica.',
 'Recorrer los cuatro cuadros y distinguir predicciones positivas de alertas reales.'),
('JHON', 'Diapositiva 11 - Dónde estuvieron las omisiones', '08:00-08:35',
 'El recobrado global oculta diferencias entre grupos. En validación externa se omitieron 13 de 14 positivos de magnitud 5,5 a 5,9; en la prueba se omitieron los cuatro positivos de ese grupo. En entrenamiento también observamos 151 falsos positivos entre magnitud 6,0 y 6,4. Estos conteos ayudan a ubicar errores, pero los grupos son pequeños: no podemos tratar esas proporciones como tasas estables para futuros terremotos.',
 'Señalar la fila 5,5-5,9 y aclarar qué columna es validación y cuál es prueba.'),
('JHON', 'Diapositiva 12 - Límites y uso responsable', '08:35-09:10',
 'Los límites principales son que el archivo presenta regularidades compatibles con datos sintéticos, que la prueba ya se había consultado y que la partición fue aleatoria, no temporal. Además, no sabemos si todas las variables estarían disponibles a tiempo. Los posibles efectos en las personas deben estudiarse con datos y actores reales; no los medimos aquí. Por ello, el modelo no emite alertas ni reemplaza a los analistas.',
 'No afirmar que los datos son definitivamente sintéticos ni que la prueba es independiente.'),
('JHON', 'Diapositiva 13 - Conclusiones y trabajo futuro', '09:10-09:55',
 'Concluimos que la logística se mantuvo según la regla de simplicidad acordada y fue la más rápida entre las configuraciones medidas. En prueba no alcanzó la meta de recobrado y produjo falsos positivos y falsos negativos que debemos considerar juntos. El análisis por permutación indica que magnitud y profundidad dominan la clasificación en este archivo, sin demostrar causalidad. Antes de pensar en un uso real, necesitamos verificar cómo se prepararon los datos, evaluar con un conjunto independiente y temporal, y trabajar con especialistas, autoridades y comunidades.',
 'Cerrar conectando el resultado con el límite de seguridad pública.'),
('JHON', 'Diapositiva 14 - Gracias', '09:55-10:00',
 'Muchas gracias. Quedamos atentos a sus preguntas.',
 'Dejar en pantalla el cierre. Las láminas 15 a 18 son respaldo para responder preguntas.'),
]

preguntas = [
('Problema, datos y alcance', [
('¿Qué predice exactamente el proyecto?', 'Predice la probabilidad de una marca retrospectiva de relevancia para tsunami en el catálogo del conjunto. No predice directamente altura de ola, llegada a costa ni confirma que ocurrió un tsunami.'),
('¿Esto ya puede emitir alertas reales?', 'No. Es un prototipo académico. Faltan datos y validación independientes, disponibilidad temporal de variables, evaluación operativa y protocolos con especialistas y autoridades.'),
('¿De dónde vienen los datos?', 'El enunciado original indica que los docentes proporcionarían datos del catálogo del USGS. No se ha verificado la cadena de preparación del CSV concreto ni sus condiciones de uso; por eso atribuimos esa procedencia al enunciado.'),
('¿Los datos son sintéticos?', 'El archivo presenta regularidades compatibles con datos sintéticos, como intervalos temporales regulares y discrepancias entre lugares y coordenadas. Son indicios, no una demostración definitiva del origen.'),
('¿Por qué una marca retrospectiva limita el proyecto?', 'Porque se conoce después de la revisión del catálogo y no equivale por sí sola a una ola observada. Además, algunos campos disponibles en el archivo podrían no existir todavía en el momento en que se necesitaría decidir.'),
('¿Cuántos datos y positivos se utilizaron?', 'El archivo contiene 8.000 eventos: 6.400 de entrenamiento y 1.600 de prueba. En entrenamiento hay 167 positivos; en prueba, 42. Esos tamaños y conteos están registrados en resultados.'),
('¿Qué hace que el problema sea desbalanceado?', 'La clase con marca es minoritaria. En entrenamiento representa aproximadamente 2,6 %. Un clasificador que siempre diga “sin marca” tendría alta exactitud, pero no detectaría ningún positivo.'),
('¿Por qué no se eliminaron todas las filas con nulos?', 'Porque se perderían eventos, incluidos positivos escasos. Se imputaron valores dentro del pipeline para que cada ajuste aprenda las estadísticas únicamente de su porción de entrenamiento.'),
('¿Cuáles son las variables y por qué son doce?', 'Son magnitud, profundidad, latitud, longitud, nst, gap, dmin, rms, tres medidas de error y magType. Se añade una interacción derivada, pero no se cuenta como variable original. Se conservaron por la indicación docente, no por una mejora demostrada de las diez menos influyentes.'),
('¿Qué es mag_x_superficial?', 'Es una interacción: toma la magnitud cuando la profundidad es menor de 70 km y cero fuera de ese rango. Permite al modelo representar una asociación observada en el archivo; no demuestra una causa física.'),
('¿Para qué se usa magNst?', 'Es una variable auxiliar para reconstruir nst cuando falta, usando la relación observada en el dataset. No se considera un predictor original adicional; falta verificar si estaría disponible a tiempo en una aplicación real.'),
]),
('Validación, modelos y umbral', [
('¿Qué es una fuga de información?', 'Ocurre cuando información de evaluación influye indebidamente en ajustes o decisiones. Las transformaciones aprendidas dentro de los folds reducen nuevas fugas, pero no borran el efecto potencial de haber explorado el conjunto completo anteriormente.'),
('¿La prueba fue realmente independiente?', 'No plenamente. Una versión anterior ya la consultó y el EDA histórico incluyó los 8.000 registros. La evaluación final del modelo congelado se registró después con autorización, pero no se puede afirmar que la partición nunca se hubiera visto.'),
('¿El código ni siquiera lee físicamente las filas de prueba?', 'No. El cargador lee el CSV completo y luego filtra entrenamiento. Las celdas de análisis usan train y el notebook solo muestra los resultados de prueba ya guardados, pero no hay aislamiento físico del CSV.'),
('¿Qué hacen los cinco folds externos y los tres internos?', 'Los cinco externos comparan el procedimiento sobre divisiones comunes de entrenamiento. Los internos se usan en el ajuste correspondiente y en la selección del umbral, para no decidirlo mirando el fold externo.'),
('¿Por qué usar las mismas particiones?', 'Para comparar alternativas sobre los mismos eventos de evaluación y reducir diferencias debidas únicamente a cómo se dividieron los datos. La semilla y las particiones se registran para reproducibilidad.'),
('¿Por qué PR-AUC y no solo exactitud o ROC AUC?', 'Porque en una clase positiva poco frecuente interesa observar la relación entre recobrado y precisión. ROC AUC también se reporta, pero una fracción pequeña de falsos positivos puede representar muchos casos cuando hay numerosos negativos.'),
('¿Qué significa PR-AUC aquí?', 'El proyecto usa average precision o precisión promedio como su PR-AUC. Para la comparación principal se calcula por cada fold externo y se promedian los valores; no es necesariamente igual a calcular una sola métrica sobre todas las probabilidades OOF agrupadas.'),
('¿Qué modelos compararon?', 'Una referencia de prevalencia, una regla exploratoria y cuatro familias supervisadas: regresión logística, bosque aleatorio, histogram gradient boosting y SVM calibrada. También se analizaron ponderación y SMOTENC.'),
('¿Por qué eligieron regresión logística?', 'Se acordó que otra alternativa la reemplazaría solo si su PR-AUC media la superaba por más que la desviación de la logística entre folds. Ninguna cumplió esa regla; se priorizó la solución más simple, además de documentar sus errores y recursos.'),
('¿Por qué no escogieron el bosque ponderado si tuvo menos falsos positivos?', 'Con el procedimiento de umbral registrado, el bosque ponderado obtuvo 213 falsos positivos frente a 233 de la logística, con 16 omisiones en ambos. Sin embargo, su PR-AUC media fue 0,685 frente a 0,712. Se aplicó la regla previa basada en la métrica principal; el compromiso de errores debe reconocerse.'),
('¿Por qué no escogieron SMOTENC?', 'En la logística su PR-AUC media fue aproximadamente 0,721 frente a 0,712 sin pesos; la diferencia es menor que la desviación de 0,052 acordada como referencia. En ese experimento el Brier también fue peor. No implica que SMOTENC sea siempre inferior.'),
('¿Qué significa el umbral 0,0798 y por qué no es 0,5?', 'Se clasifica como positivo cuando la probabilidad es al menos el umbral. El valor se eligió en entrenamiento como el mayor candidato que alcanzaba el recobrado interno objetivo con el procedimiento acordado. No es la probabilidad mínima físicamente necesaria para un tsunami.'),
('¿La meta de recobrado de 0,90 estaba garantizada?', 'No. Era una meta para elegir el umbral en entrenamiento. La validación externa y la prueba estiman su comportamiento fuera de esa selección; en la prueba registrada se observó 0,833.'),
('¿Qué es K-means y qué aportó?', 'Es una técnica no supervisada de agrupación. Aquí formó cinco grupos con coordenadas de entrenamiento sin usar la marca; se usaron en una comparación regional exploratoria. No son regiones administrativas ni prueban equidad.'),
('¿Por qué conservar doce variables si predominan magnitud y profundidad?', 'El docente indicó usar al menos siete u ocho originales y el equipo aprobó doce. La importancia por permutación muestra que magnitud y profundidad dominan en este archivo; conservar las demás no demostró mejorar frente a conjuntos más reducidos.'),
]),
('Resultados, errores y restricciones', [
('¿Qué significan precisión y recobrado?', 'Recobrado es la fracción de positivos reales detectados: 35 de 42 en prueba. Precisión es la fracción de predicciones positivas que coinciden con la marca: 35 de 102. Responden preguntas distintas.'),
('¿Cómo se obtuvo la matriz de confusión de prueba?', 'Es el resultado guardado al aplicar el umbral congelado: 1.491 verdaderos negativos, 67 falsos positivos, siete falsos negativos y 35 verdaderos positivos. El notebook la muestra sin volver a predecir.'),
('¿Qué son un falso negativo y un falso positivo en este proyecto?', 'Un falso negativo es un evento con marca que el clasificador no marca como positivo. Un falso positivo es una predicción positiva para un evento sin esa marca. Sus consecuencias reales serían contextuales y no fueron medidas aquí.'),
('¿Qué reveló el análisis por magnitud?', 'En validación externa se omitieron 13 de 14 positivos de magnitud 5,5 a 5,9; en prueba se omitieron cuatro de cuatro. Son grupos pequeños, por lo que no podemos generalizar esas tasas.'),
('¿Qué muestra la importancia por permutación?', 'Mide cuánto cae la PR-AUC cuando se desordena una entrada en validación. Las caídas medias registradas fueron 0,667 para magnitud y 0,326 para profundidad; incluyen el efecto de la interacción y no prueban causalidad.'),
('¿Qué significa el intervalo de Wilson de 0,694 a 0,917?', 'Es un intervalo del 95 % para el recobrado observado de 35 aciertos entre 42 positivos, bajo sus supuestos. Refleja incertidumbre por el tamaño de muestra, pero no corrige la exposición histórica de prueba ni garantiza desempeño futuro.'),
('¿Qué es el Brier y qué resultado hubo?', 'Es el error cuadrático medio entre las probabilidades y las etiquetas. En prueba fue aproximadamente 0,015. Un valor bajo por sí solo no demuestra que las probabilidades estén perfectamente calibradas, especialmente con clases desbalanceadas.'),
('¿Por qué la ROC AUC es alta si la precisión es baja?', 'La ROC AUC evalúa el ordenamiento mediante tasas sobre ambas clases. Como hay muchos negativos, 67 falsos positivos son una fracción pequeña de ellos, aunque representen 67 de 102 predicciones positivas. Por eso mostramos ambas perspectivas.'),
('¿Cómo midieron eficiencia?', 'Se realizaron diez ajustes e inferencias por modelo con parámetros fijos, un hilo y el mismo entrenamiento, en un equipo. Se reportan medianas; la inferencia sobre train se usó para medir tiempo, no como evaluación de desempeño.'),
('¿La memoria y el CO2 fueron medidos exactamente?', 'El RSS es el pico muestreado del proceso completo, no memoria exclusiva del modelo. CodeCarbon estimó emisiones para diez corridas: usó Perú como supuesto y CPU por carga con potencia de referencia, sin medición directa de energía. No mide el ciclo de vida completo.'),
('¿La logística es siempre la mejor o la más rápida?', 'No. Fue seleccionada bajo la regla y las alternativas registradas y tuvo menor mediana de ajuste entre las configuraciones medidas en ese equipo. No se ha demostrado que sea la mejor o la más rápida en otros datos o entornos.'),
('¿Qué restricciones de privacidad y ciberseguridad consideraron?', 'No se añadieron datos personales; se cita la fuente declarada y quedan por verificar las condiciones de uso del CSV. Versiones, semillas y huellas ayudan a detectar diferencias, pero no impiden manipulación ni garantizan autenticidad.'),
('¿Cómo evaluaron los impactos sociales y ambientales?', 'Se identificaron como riesgos y restricciones: omisiones, fatiga por falsos positivos, confianza, equidad y posibles efectos en comunidades y entorno. No se midieron impactos reales ni se hicieron entrevistas con los afectados.'),
('¿Qué harían antes de un uso real?', 'Verificar la procedencia y preparación de los datos, definir qué variables existen al momento de decidir, evaluar con datos independientes y en orden temporal, estudiar calibración y errores por grupos y establecer protocolos con expertos, autoridades y comunidades.'),
('¿Por qué no cambiaron el modelo tras ver la prueba?', 'Porque usar prueba para elegir un nuevo modelo o umbral comprometería aún más su papel de evaluación. El modelo y el umbral quedaron congelados; cualquier evaluación adicional requiere el protocolo y las autorizaciones del equipo.'),
])]

def p(texto, estilo='CuerpoGuion'):
    return Paragraph(escape(texto), styles[estilo])

def pie(canvas, doc):
    canvas.setStrokeColor(colors.HexColor('#d8c3cb'))
    canvas.line(1.8*cm, 1.45*cm, 19.2*cm, 1.45*cm)
    canvas.setFont('ArialLocal', 8)
    canvas.setFillColor(GRIS)
    canvas.drawString(1.8*cm, 1.0*cm, 'Proyecto semestral - Aprendizaje Automático | UNSAAC')
    canvas.drawRightString(19.2*cm, 1.0*cm, str(doc.page))

def main():
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(SALIDA), pagesize=(21*cm, 29.7*cm), leftMargin=1.8*cm, rightMargin=1.8*cm,
                            topMargin=1.7*cm, bottomMargin=2*cm, title='Guion y preguntas - Proyecto tsunami',
                            author='Equipo del proyecto semestral')
    story = [Paragraph('Guion de exposición<br/>y preguntas de defensa', styles['TituloGuion']),
             p('Predicción de una marca de tsunami a partir de observaciones sísmicas', 'SubGuion'),
             p('Duración: 10:00 minutos | Eduardo, Luis y Jhon | Presentación: 28 de diciembre de 2026, desde las 09:00.', 'CuerpoGuion'),
             p('El texto sigue las diapositivas aprobadas en presentacion/main.pdf. Los tiempos son metas de ensayo, no una medición de lectura. Las respuestas son de estudio para los tres y no forman parte de los diez minutos.', 'NotaGuion')]
    filas = [[p('Participante','TablaGuion'),p('Intervalo','TablaGuion'),p('Láminas y tema','TablaGuion')],
             [p('Eduardo','TablaGuion'),p('00:00-03:20','TablaGuion'),p('1-4: problema, requisitos y restricciones','TablaGuion')],
             [p('Luis','TablaGuion'),p('03:20-06:40','TablaGuion'),p('5-8: datos, preparación y modelos','TablaGuion')],
             [p('Jhon','TablaGuion'),p('06:40-10:00','TablaGuion'),p('9-14: resultados, límites y cierre','TablaGuion')]]
    tabla=Table(filas,colWidths=[3.3*cm,3.3*cm,10.8*cm],repeatRows=1,hAlign='LEFT')
    tabla.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),SUAVE),('LINEBELOW',(0,0),(-1,0),.8,VINO),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7)]))
    story += [tabla, Spacer(1,10), p('Uso: ensayen con cronómetro; los tiempos incluyen cambios de lámina y pausas. Si se exceden, acorten ejemplos, no eliminen las limitaciones ni cambien los resultados. En las preguntas, cualquiera debe poder responder sobre todo el proyecto.', 'NotaGuion'), PageBreak(), Paragraph('1. Guion de los diez minutos', styles['SeccionGuion'])]
    anterior = None
    for persona,titulo,tiempo,texto,indicacion in guion:
        if persona != anterior:
            story.append(Paragraph(persona + ' | ' + {'EDUARDO':'00:00-03:20','LUIS':'03:20-06:40','JHON':'06:40-10:00'}[persona], styles['SeccionGuion']))
            anterior=persona
        story += [Paragraph(escape(titulo+' | '+tiempo),styles['BloqueGuion']),p(texto)]
        if not titulo.startswith('Diapositiva 14'):
            story.append(p('Apoyo: '+indicacion,'NotaGuion'))
    story += [PageBreak(),Paragraph('2. Preguntas probables y respuestas',styles['SeccionGuion']),p('Son respuestas de referencia, no preguntas garantizadas. Expliquen con sus propias palabras y señalen la lámina de respaldo cuando ayude. Las preguntas y respuestas no están incluidas en los diez minutos.', 'NotaGuion')]
    qnum=0
    for tema,pares in preguntas:
        story.append(Paragraph(escape(tema),styles['SeccionGuion']))
        for pregunta,respuesta in pares:
            qnum+=1
            story.append(KeepTogether([Paragraph(escape(f'{qnum}. {pregunta}'),styles['PreguntaGuion']),p(respuesta)]))
    story += [Spacer(1,8),Paragraph('3. Comprobación antes de exponer',styles['SeccionGuion']),
              p('Ensayen con las 14 láminas principales y cronómetro. Comprueben que los cambios de expositor ocurran en 03:20 y 06:40. Si el tiempo se excede, ajusten el texto y vuelvan a medirlo; no omitan que la prueba tuvo exposición histórica ni que el prototipo no es operativo.'),
              p('Durante las preguntas, usen los respaldos 15-18: desbalance, curvas de prueba, importancia de variables y reproducibilidad. Si no conocen un dato, indiquen la limitación y consulten el paper o los resultados registrados.'),
              p('Fuentes internas: presentacion/main.tex y main.pdf; paper/main.tex; resultados/modelo_final.json, evaluacion_prueba.json, e2_logistica_umbrales.json, b_random_forest_umbral.json, c_errores.json, c_interpretacion.json, c_regiones.json y eficiencia.json; docs/enunciado.docx y docs/plan-cierre-26-diciembre.md.', 'NotaGuion')]
    doc.build(story,onFirstPage=pie,onLaterPages=pie)
    print('PDF generado:', SALIDA, '| preguntas:',qnum)

if __name__ == '__main__':
    main()
