-- ElevenLabs Dubbing Can Now Sing and Match the Speaker's Lips to the New Language
-- Источник: https://elevenlabs.io/docs/changelog. Идемпотентно.

DELETE FROM news WHERE slug = 'elevenlabs-lipsync-dubbing-2-5';
INSERT INTO news (slug, lang, category, cat_label, cat_color, source, source_url, date, title, summary, body, image_url, published)
VALUES ('elevenlabs-lipsync-dubbing-2-5', 'en', 'tools', $t$Tools$t$, '#2dd4a0', $t$ElevenLabs$t$, $t$https://elevenlabs.io/docs/changelog$t$, '2026-12-21', $t$ElevenLabs Dubbing Can Now Sing and Match the Speaker's Lips to the New Language$t$, $t$Dubbing v2.5 translates speech and singing into 90+ languages and became the default model for everyone on December 21. A second model, Eleven Lipsync, moves the lips of the person on screen to match the new audio. Through the API, one minute in one language with lip sync comes to $5.50.$t$, $t$<p>A translated video usually gives itself away in two places: songs stay in the original language, and the lips do not match the words. <a href="/tools/elevenlabs.html">ElevenLabs</a> released models for both in December. Dubbing v2.5 was announced on December 15, Eleven Lipsync on December 17, and on December 21 v2.5 became the default model in all workspaces.</p>
<h2>Dubbing v2.5: speech and songs together</h2>
<p>The model works with 90+ languages. It translates singing along with speech and keeps the melody, rhythm and pitch, while the music and other sounds stay as they were. You do not have to split the recording into tracks.</p>
<p>ElevenLabs says that in its own tests v2.5 left 64% fewer fragments undubbed than v2 and carried over the original language's accent 51% less often. We have not seen independent tests.</p>
<h2>Eleven Lipsync: lips follow the new audio</h2>
<p>You give it a video and a new audio track. It changes only the mouth and lower face, and people who are silent stay as filmed. It also works without translation: you can replace a line in the same language if the phrases keep about the same length.</p>
<p>Lipsync accepts recordings of up to 60 minutes at 1080p or below, and up to 15 minutes in 4K. It is available on paid plans.</p>
<h2>What it costs</h2>
<p>API prices, before tax:</p>
<p><strong>Dubbing v2.5:</strong> $2.20 per minute of the original for each language.<br><strong>Lipsync:</strong> $3.30 per minute up to 1080p, $4.95 in 4K.</p>
<p>By our calculation, one minute in one language with lip sync costs $5.50 in 1080p or $7.15 in 4K. A five-minute video in three languages comes to $82.50 in 1080p. We did not find how many credits Lipsync uses inside the app.</p>
<h2>Limits</h2>
<p>— In the app a file can be up to 1 GB and 180 minutes long, with up to 32 speakers.<br>— On the free plan the dubbed result carries a watermark.<br>— You need the rights to the audio you upload, including the music.</p>
<h2>What this means if you translate videos</h2>
<p>Lip sync is worth paying for when a person talks to the camera: courses, interviews, ads. For screen recordings and voice-over, ordinary dubbing is enough and costs less than half as much. Ask a native speaker to check the translation before publishing, especially the songs.</p>
<p><a href="/tools/heygen.html">HeyGen</a> also translates videos with lip sync, so run the same minute through both. If you only need a voice, see our picks for <a href="/ai-for/voiceover.html">voice-over</a>.</p>$t$, $t$https://aitoolfit.ai/media/news/elevenlabs-lipsync-dubbing-2-5.jpg$t$, true);
INSERT INTO news (slug, lang, category, cat_label, cat_color, source, source_url, date, title, summary, body, image_url, published)
VALUES ('elevenlabs-lipsync-dubbing-2-5', 'es', 'tools', $t$Herramientas$t$, '#2dd4a0', $t$ElevenLabs$t$, $t$https://elevenlabs.io/docs/changelog$t$, '2026-12-21', $t$El doblaje de ElevenLabs ya canta y ajusta los labios del hablante al nuevo idioma$t$, $t$Dubbing v2.5 traduce el habla y el canto a más de 90 idiomas y desde el 21 de diciembre es el modelo predeterminado para todos. Un segundo modelo, Eleven Lipsync, mueve los labios de la persona en pantalla para que encajen con el nuevo audio. A través de la API, un minuto en un idioma con sincronización labial sale por $5.50.$t$, $t$<p>Un vídeo traducido suele delatarse en dos cosas: las canciones se quedan en el idioma original y los labios no coinciden con las palabras. <a href="/tools/elevenlabs.html">ElevenLabs</a> lanzó en diciembre modelos para ambos problemas. Dubbing v2.5 se anunció el 15 de diciembre, Eleven Lipsync el 17, y el 21 de diciembre v2.5 pasó a ser el modelo predeterminado en todos los espacios de trabajo.</p>
<h2>Dubbing v2.5: habla y canciones a la vez</h2>
<p>El modelo trabaja con más de 90 idiomas. Traduce el canto junto con el habla y conserva la melodía, el ritmo y el tono, mientras que la música y los demás sonidos se quedan como estaban. No hace falta separar la grabación en pistas.</p>
<p>ElevenLabs afirma que, en sus propias pruebas, v2.5 dejó un 64% menos de fragmentos sin doblar que v2 y arrastró el acento del idioma original un 51% menos de veces. No hemos visto pruebas independientes.</p>
<h2>Eleven Lipsync: los labios siguen el nuevo audio</h2>
<p>Le das un vídeo y una nueva pista de audio. Solo cambia la boca y la parte inferior de la cara, y las personas que están calladas quedan tal como se grabaron. También funciona sin traducción: puedes sustituir una frase en el mismo idioma si mantiene más o menos la misma duración.</p>
<p>Lipsync admite grabaciones de hasta 60 minutos a 1080p o menos, y de hasta 15 minutos en 4K. Está disponible en los planes de pago.</p>
<h2>Cuánto cuesta</h2>
<p>Precios de la API, sin impuestos:</p>
<p><strong>Dubbing v2.5:</strong> $2.20 por minuto del original y por cada idioma.<br><strong>Lipsync:</strong> $3.30 por minuto hasta 1080p, $4.95 en 4K.</p>
<p>Según nuestros cálculos, un minuto en un idioma con sincronización labial cuesta $5.50 en 1080p o $7.15 en 4K. Un vídeo de cinco minutos en tres idiomas sale por $82.50 en 1080p. No hemos encontrado cuántos créditos consume Lipsync dentro de la app.</p>
<h2>Límites</h2>
<p>— En la app, un archivo puede ocupar hasta 1 GB y durar hasta 180 minutos, con un máximo de 32 hablantes.<br>— En el plan gratuito, el resultado doblado lleva marca de agua.<br>— Necesitas tener los derechos del audio que subes, incluida la música.</p>
<h2>Qué significa esto si traduces vídeos</h2>
<p>Vale la pena pagar por la sincronización labial cuando una persona habla a cámara: cursos, entrevistas, anuncios. Para grabaciones de pantalla y voz en off basta con el doblaje normal, que cuesta menos de la mitad. Pide a un hablante nativo que revise la traducción antes de publicar, sobre todo las canciones.</p>
<p><a href="/tools/heygen.html">HeyGen</a> también traduce vídeos con sincronización labial, así que prueba el mismo minuto en los dos. Si solo necesitas una voz, consulta nuestra selección para <a href="/ai-for/voiceover.html">locución</a>.</p>$t$, $t$https://aitoolfit.ai/media/news/elevenlabs-lipsync-dubbing-2-5.jpg$t$, true);
INSERT INTO news (slug, lang, category, cat_label, cat_color, source, source_url, date, title, summary, body, image_url, published)
VALUES ('elevenlabs-lipsync-dubbing-2-5', 'de', 'tools', $t$Tools$t$, '#2dd4a0', $t$ElevenLabs$t$, $t$https://elevenlabs.io/docs/changelog$t$, '2026-12-21', $t$ElevenLabs Dubbing kann jetzt singen und passt die Lippen an die neue Sprache an$t$, $t$Dubbing v2.5 übersetzt Sprache und Gesang in mehr als 90 Sprachen und ist seit dem 21. Dezember für alle das Standardmodell. Ein zweites Modell, Eleven Lipsync, passt die Lippenbewegungen der Person im Bild an den neuen Ton an. Über die API kostet eine Minute in einer Sprache mit Lippensynchronisation $5.50.$t$, $t$<p>Ein übersetztes Video verrät sich meist an zwei Stellen: Lieder bleiben in der Originalsprache, und die Lippen passen nicht zu den Worten. <a href="/tools/elevenlabs.html">ElevenLabs</a> hat im Dezember für beides Modelle veröffentlicht. Dubbing v2.5 wurde am 15. Dezember angekündigt, Eleven Lipsync am 17. Dezember, und seit dem 21. Dezember ist v2.5 in allen Workspaces das Standardmodell.</p>
<h2>Dubbing v2.5: Sprache und Lieder zusammen</h2>
<p>Das Modell arbeitet mit mehr als 90 Sprachen. Es übersetzt Gesang zusammen mit der Sprache und behält Melodie, Rhythmus und Tonhöhe bei, während Musik und andere Geräusche unverändert bleiben. Sie müssen die Aufnahme nicht in einzelne Spuren zerlegen.</p>
<p>Laut ElevenLabs ließ v2.5 in eigenen Tests 64% weniger Passagen unsynchronisiert als v2 und übernahm den Akzent der Originalsprache 51% seltener. Unabhängige Tests haben wir nicht gesehen.</p>
<h2>Eleven Lipsync: Die Lippen folgen dem neuen Ton</h2>
<p>Sie geben dem Modell ein Video und eine neue Tonspur. Es verändert nur den Mund und die untere Gesichtshälfte, und wer gerade nicht spricht, bleibt wie gefilmt. Das funktioniert auch ohne Übersetzung: Sie können einen Satz in derselben Sprache ersetzen, wenn die Länge der Phrasen ungefähr gleich bleibt.</p>
<p>Lipsync nimmt Aufnahmen von bis zu 60 Minuten in 1080p oder darunter an und bis zu 15 Minuten in 4K. Verfügbar ist es in den kostenpflichtigen Tarifen.</p>
<h2>Was es kostet</h2>
<p>API-Preise, vor Steuern:</p>
<p><strong>Dubbing v2.5:</strong> $2.20 pro Minute des Originals und Sprache.<br><strong>Lipsync:</strong> $3.30 pro Minute bis 1080p, $4.95 in 4K.</p>
<p>Nach unserer Rechnung kostet eine Minute in einer Sprache mit Lippensynchronisation $5.50 in 1080p oder $7.15 in 4K. Ein fünfminütiges Video in drei Sprachen kommt auf $82.50 in 1080p. Wie viele Credits Lipsync in der App verbraucht, konnten wir nicht herausfinden.</p>
<h2>Einschränkungen</h2>
<p>— In der App darf eine Datei bis zu 1 GB groß und 180 Minuten lang sein, mit bis zu 32 Sprechern.<br>— Im Gratis-Tarif trägt das synchronisierte Ergebnis ein Wasserzeichen.<br>— Sie benötigen die Rechte an dem Ton, den Sie hochladen, auch an der Musik.</p>
<h2>Was das bedeutet, wenn Sie Videos übersetzen</h2>
<p>Die Lippensynchronisation lohnt sich, wenn jemand in die Kamera spricht: bei Kursen, Interviews, Werbung. Für Bildschirmaufnahmen und Off-Stimmen reicht die normale Synchronisation, sie kostet weniger als die Hälfte. Lassen Sie die Übersetzung vor der Veröffentlichung von einem Muttersprachler prüfen, vor allem die Lieder.</p>
<p>Auch <a href="/tools/heygen.html">HeyGen</a> übersetzt Videos mit Lippensynchronisation. Testen Sie also dieselbe Minute mit beiden. Wenn Sie nur eine Stimme brauchen, sehen Sie sich unsere Auswahl für <a href="/ai-for/voiceover.html">Voiceover</a> an.</p>$t$, $t$https://aitoolfit.ai/media/news/elevenlabs-lipsync-dubbing-2-5.jpg$t$, true);
INSERT INTO news (slug, lang, category, cat_label, cat_color, source, source_url, date, title, summary, body, image_url, published)
VALUES ('elevenlabs-lipsync-dubbing-2-5', 'ru', 'tools', $t$Инструменты$t$, '#2dd4a0', $t$ElevenLabs$t$, $t$https://elevenlabs.io/docs/changelog$t$, '2026-12-21', $t$Дубляж ElevenLabs научился петь и подгонять губы говорящего под новый язык$t$, $t$Dubbing v2.5 переводит речь и пение на 90+ языков и с 21 декабря стоит по умолчанию у всех. Вторая модель, Eleven Lipsync, двигает губы человека в кадре под новый звук. Через API минута на одном языке вместе с губами обходится в $5.50.$t$, $t$<p>Переведённое видео обычно выдают две вещи: песни остаются на языке оригинала, а губы не совпадают со словами. В декабре <a href="/tools/elevenlabs.html">ElevenLabs</a> выпустил модели для того и другого. Dubbing v2.5 анонсировали 15 декабря, Eleven Lipsync — 17 декабря, а 21 декабря v2.5 стала моделью по умолчанию во всех рабочих пространствах.</p>
<h2>Dubbing v2.5: речь и песни вместе</h2>
<p>Модель работает с 90+ языками. Она переводит пение вместе с речью и сохраняет мелодию, ритм и высоту, а музыка и остальные звуки остаются прежними. Разделять запись на дорожки не нужно.</p>
<p>По собственным тестам ElevenLabs, v2.5 оставляет на 64% меньше непереведённых фрагментов, чем v2, и на 51% реже переносит акцент исходного языка. Независимых тестов мы не видели.</p>
<h2>Eleven Lipsync: губы под новый звук</h2>
<p>Вы даёте видео и новую звуковую дорожку. Модель меняет только рот и нижнюю часть лица, а те, кто молчит, остаются как сняты. Работает и без перевода: можно заменить реплику на том же языке, если длина фраз примерно сохраняется.</p>
<p>Lipsync принимает записи до 60 минут в 1080p и ниже и до 15 минут в 4K. Доступен на платных тарифах.</p>
<h2>Сколько это стоит</h2>
<p>Цены API, без налогов:</p>
<p><strong>Dubbing v2.5:</strong> $2.20 за минуту оригинала на каждый язык.<br><strong>Lipsync:</strong> $3.30 за минуту до 1080p, $4.95 в 4K.</p>
<p>По нашему расчёту, минута на одном языке вместе с губами стоит $5.50 в 1080p или $7.15 в 4K. Пятиминутный ролик на трёх языках — $82.50 в 1080p. Сколько кредитов Lipsync тратит внутри приложения, мы не нашли.</p>
<h2>Ограничения</h2>
<p>— В приложении файл может быть до 1 ГБ и 180 минут, говорящих — до 32.<br>— На бесплатном тарифе на результате дубляжа есть водяной знак.<br>— Нужны права на загружаемый звук, включая музыку.</p>
<h2>Что это значит, если вы переводите видео</h2>
<p>За подгонку губ стоит платить, когда человек говорит в камеру: курсы, интервью, реклама. Для записей экрана и закадрового голоса хватит обычного дубляжа, он обойдётся больше чем вдвое дешевле. Перед публикацией дайте перевод на проверку носителю языка, особенно песни.</p>
<p><a href="/tools/heygen.html">HeyGen</a> тоже переводит видео с подгонкой губ, поэтому прогоните одну и ту же минуту через оба сервиса. Если нужен только голос, смотрите нашу подборку <a href="/ai-for/voiceover.html">для озвучки</a>.</p>$t$, $t$https://aitoolfit.ai/media/news/elevenlabs-lipsync-dubbing-2-5.jpg$t$, true);
INSERT INTO news (slug, lang, category, cat_label, cat_color, source, source_url, date, title, summary, body, image_url, published)
VALUES ('elevenlabs-lipsync-dubbing-2-5', 'ua', 'tools', $t$Інструменти$t$, '#2dd4a0', $t$ElevenLabs$t$, $t$https://elevenlabs.io/docs/changelog$t$, '2026-12-21', $t$Дубляж ElevenLabs тепер уміє співати й підлаштовувати губи мовця під нову мову$t$, $t$Dubbing v2.5 перекладає мовлення і спів 90+ мовами й з 21 грудня є типовою моделлю для всіх. Друга модель, Eleven Lipsync, рухає губами людини в кадрі відповідно до нового звуку. Через API одна хвилина однією мовою разом із синхронізацією губ коштує $5.50.$t$, $t$<p>Перекладене відео зазвичай видають дві речі: пісні лишаються мовою оригіналу, а губи не збігаються зі словами. У грудні <a href="/tools/elevenlabs.html">ElevenLabs</a> випустив моделі для обох випадків. Dubbing v2.5 анонсували 15 грудня, Eleven Lipsync — 17 грудня, а 21 грудня v2.5 стала типовою моделлю в усіх робочих просторах.</p>
<h2>Dubbing v2.5: мовлення й пісні разом</h2>
<p>Модель працює з 90+ мовами. Вона перекладає спів разом із мовленням і зберігає мелодію, ритм та висоту звуку, а музика й інші звуки лишаються такими, як були. Розділяти запис на доріжки не потрібно.</p>
<p>ElevenLabs стверджує, що в її власних тестах v2.5 залишила на 64% менше недубльованих фрагментів, ніж v2, і на 51% рідше переносила акцент мови оригіналу. Незалежних тестів ми не бачили.</p>
<h2>Eleven Lipsync: губи рухаються під новий звук</h2>
<p>Ви даєте моделі відео й нову звукову доріжку. Вона змінює лише рот і нижню частину обличчя, а ті, хто мовчить, лишаються такими, як їх зняли. Працює і без перекладу: можна замінити репліку тією самою мовою, якщо тривалість фраз приблизно зберігається.</p>
<p>Lipsync приймає записи до 60 хвилин у 1080p чи нижчій якості та до 15 хвилин у 4K. Модель доступна на платних тарифах.</p>
<h2>Скільки це коштує</h2>
<p>Ціни API, без податків:</p>
<p><strong>Dubbing v2.5:</strong> $2.20 за хвилину оригіналу для кожної мови.<br><strong>Lipsync:</strong> $3.30 за хвилину до 1080p, $4.95 у 4K.</p>
<p>За нашими підрахунками, одна хвилина однією мовою із синхронізацією губ коштує $5.50 у 1080p або $7.15 у 4K. П’ятихвилинне відео трьома мовами обійдеться у $82.50 в 1080p. Скільки кредитів Lipsync витрачає в самому застосунку, ми не знайшли.</p>
<h2>Обмеження</h2>
<p>— У застосунку файл може мати до 1 ГБ і тривати до 180 хвилин, мовців може бути до 32.<br>— На безкоштовному тарифі на результаті дубляжу є водяний знак.<br>— Потрібні права на звук, який ви завантажуєте, зокрема на музику.</p>
<h2>Що це означає, якщо ви перекладаєте відео</h2>
<p>За синхронізацію губ варто платити, коли людина говорить у камеру: курси, інтерв’ю, реклама. Для записів екрана й закадрового голосу вистачить звичайного дубляжу, і коштує він більш ніж удвічі дешевше. Перед публікацією попросіть носія мови перевірити переклад, особливо пісні.</p>
<p><a href="/tools/heygen.html">HeyGen</a> теж перекладає відео із синхронізацією губ, тож проженіть ту саму хвилину через обидва сервіси. Якщо потрібен лише голос, перегляньте нашу добірку <a href="/ai-for/voiceover.html">для озвучення</a>.</p>$t$, $t$https://aitoolfit.ai/media/news/elevenlabs-lipsync-dubbing-2-5.jpg$t$, true);
INSERT INTO news (slug, lang, category, cat_label, cat_color, source, source_url, date, title, summary, body, image_url, published)
VALUES ('elevenlabs-lipsync-dubbing-2-5', 'he', 'tools', $t$כלים$t$, '#2dd4a0', $t$ElevenLabs$t$, $t$https://elevenlabs.io/docs/changelog$t$, '2026-12-21', $t$הדיבוב של ElevenLabs יודע עכשיו לשיר ולהתאים את השפתיים של הדובר לשפה החדשה$t$, $t$Dubbing v2.5 מתרגם דיבור ושירה ליותר מ־90 שפות, וב־21 בדצמבר הפך למודל ברירת המחדל לכולם. מודל נוסף, Eleven Lipsync, מזיז את שפתי האדם שעל המסך בהתאם לפס הקול החדש. דרך ה־API, דקה אחת בשפה אחת כולל סנכרון שפתיים עולה $5.50.$t$, $t$<p>סרטון מתורגם מסגיר את עצמו בדרך כלל בשני מקומות: השירים נשארים בשפת המקור, והשפתיים לא תואמות את המילים. בדצמבר השיקה <a href="/tools/elevenlabs.html">ElevenLabs</a> מודלים לשתי הבעיות. Dubbing v2.5 הוכרז ב־15 בדצמבר, Eleven Lipsync ב־17 בדצמבר, וב־21 בדצמבר הפך v2.5 למודל ברירת המחדל בכל סביבות העבודה.</p>
<h2>Dubbing v2.5: דיבור ושירים יחד</h2>
<p>המודל עובד עם יותר מ־90 שפות. הוא מתרגם את השירה יחד עם הדיבור ושומר על הלחן, על הקצב ועל גובה הצליל, והמוזיקה ושאר הצלילים נשארים כפי שהיו. אין צורך לפצל את ההקלטה לערוצים.</p>
<p>לדברי ElevenLabs, בבדיקות שערכה בעצמה v2.5 השאיר 64% פחות קטעים לא מדובבים מאשר v2, והעביר את המבטא של שפת המקור בתדירות נמוכה ב־51%. לא ראינו בדיקות עצמאיות.</p>
<h2>Eleven Lipsync: השפתיים עוקבות אחרי פס הקול החדש</h2>
<p>נותנים למודל סרטון ופס קול חדש. הוא משנה רק את הפה ואת החלק התחתון של הפנים, ומי ששותק נשאר כפי שצולם. זה עובד גם בלי תרגום: אפשר להחליף משפט באותה שפה, אם אורך המשפטים נשאר דומה.</p>
<p>Lipsync מקבל הקלטות של עד 60 דקות ב־1080p ומטה, ועד 15 דקות ב־4K. הוא זמין בתוכניות בתשלום.</p>
<h2>כמה זה עולה</h2>
<p>מחירי ה־API, לפני מס:</p>
<p><strong>Dubbing v2.5:</strong> $2.20 לדקה של המקור, לכל שפה.<br><strong>Lipsync:</strong> $3.30 לדקה עד 1080p, $4.95 ב־4K.</p>
<p>לפי החישוב שלנו, דקה אחת בשפה אחת עם סנכרון שפתיים עולה $5.50 ב־1080p או $7.15 ב־4K. סרטון של חמש דקות בשלוש שפות יוצא $82.50 ב־1080p. לא מצאנו כמה קרדיטים Lipsync צורך בתוך האפליקציה.</p>
<h2>מגבלות</h2>
<p>— באפליקציה קובץ יכול להגיע עד 1 GB ועד 180 דקות, עם עד 32 דוברים.<br>— בתוכנית החינמית התוצאה המדובבת כוללת סימן מים.<br>— צריך להחזיק בזכויות על האודיו שמעלים, כולל המוזיקה.</p>
<h2>מה זה אומר אם אתם מתרגמים סרטונים</h2>
<p>על סנכרון שפתיים כדאי לשלם כשאדם מדבר למצלמה: קורסים, ראיונות, פרסומות. להקלטות מסך ולקריינות מספיק דיבוב רגיל, והוא עולה פחות מחצי. לפני הפרסום בקשו מדובר ילידי של השפה לבדוק את התרגום, במיוחד את השירים.</p>
<p>גם <a href="/tools/heygen.html">HeyGen</a> מתרגמת סרטונים עם סנכרון שפתיים, אז כדאי להריץ את אותה דקה בשני השירותים. אם אתם צריכים רק קול, ראו את ההמלצות שלנו <a href="/ai-for/voiceover.html">לקריינות</a>.</p>$t$, $t$https://aitoolfit.ai/media/news/elevenlabs-lipsync-dubbing-2-5.jpg$t$, true);
INSERT INTO news (slug, lang, category, cat_label, cat_color, source, source_url, date, title, summary, body, image_url, published)
VALUES ('elevenlabs-lipsync-dubbing-2-5', 'fr', 'tools', $t$Outils$t$, '#2dd4a0', $t$ElevenLabs$t$, $t$https://elevenlabs.io/docs/changelog$t$, '2026-12-21', $t$Le doublage d'ElevenLabs sait maintenant chanter et adapter les lèvres à la nouvelle langue$t$, $t$Dubbing v2.5 traduit la parole et le chant dans plus de 90 langues et est devenu le modèle par défaut pour tous le 21 décembre. Un second modèle, Eleven Lipsync, adapte les lèvres de la personne à l'écran au nouvel audio. Via l'API, une minute dans une langue avec synchronisation labiale revient à $5.50.$t$, $t$<p>Une vidéo traduite se trahit en général de deux façons : les chansons restent dans la langue d'origine et les lèvres ne correspondent pas aux paroles. En décembre, <a href="/tools/elevenlabs.html">ElevenLabs</a> a sorti des modèles pour ces deux problèmes. Dubbing v2.5 a été annoncé le 15 décembre, Eleven Lipsync le 17 décembre, et le 21 décembre v2.5 est devenu le modèle par défaut dans tous les espaces de travail.</p>
<h2>Dubbing v2.5 : la parole et les chansons ensemble</h2>
<p>Le modèle prend en charge plus de 90 langues. Il traduit le chant en même temps que la parole et conserve la mélodie, le rythme et la hauteur, tandis que la musique et les autres sons restent inchangés. Vous n'avez pas à séparer l'enregistrement en pistes.</p>
<p>ElevenLabs affirme que, dans ses propres tests, v2.5 a laissé 64% de passages non doublés en moins que v2 et a conservé l'accent de la langue d'origine 51% moins souvent. Nous n'avons pas vu de tests indépendants.</p>
<h2>Eleven Lipsync : les lèvres suivent le nouvel audio</h2>
<p>Vous lui fournissez une vidéo et une nouvelle piste audio. Il ne modifie que la bouche et le bas du visage, et les personnes silencieuses restent telles qu'elles ont été filmées. Il fonctionne aussi sans traduction : vous pouvez remplacer une réplique dans la même langue si les phrases gardent à peu près la même longueur.</p>
<p>Lipsync accepte des enregistrements allant jusqu'à 60 minutes en 1080p ou moins, et jusqu'à 15 minutes en 4K. Il est disponible avec les forfaits payants.</p>
<h2>Combien ça coûte</h2>
<p>Tarifs de l'API, hors taxes :</p>
<p><strong>Dubbing v2.5 :</strong> $2.20 par minute de l'original et par langue.<br><strong>Lipsync :</strong> $3.30 par minute jusqu'à 1080p, $4.95 en 4K.</p>
<p>D'après notre calcul, une minute dans une langue avec synchronisation labiale coûte $5.50 en 1080p ou $7.15 en 4K. Une vidéo de cinq minutes en trois langues revient à $82.50 en 1080p. Nous n'avons pas trouvé combien de crédits Lipsync consomme dans l'application.</p>
<h2>Limites</h2>
<p>— Dans l'application, un fichier peut atteindre 1 Go et 180 minutes, avec 32 intervenants au maximum.<br>— Avec le forfait gratuit, le résultat doublé porte un filigrane.<br>— Vous devez détenir les droits sur l'audio que vous importez, musique comprise.</p>
<h2>Ce que cela signifie si vous traduisez des vidéos</h2>
<p>La synchronisation labiale vaut son prix quand une personne parle face caméra : cours, interviews, publicités. Pour les captures d'écran vidéo et les voix off, le doublage ordinaire suffit et coûte moins de la moitié. Faites relire la traduction par un locuteur natif avant de publier, surtout les chansons.</p>
<p><a href="/tools/heygen.html">HeyGen</a> traduit aussi des vidéos avec synchronisation labiale : testez donc la même minute dans les deux. Si vous avez seulement besoin d'une voix, consultez notre sélection pour la <a href="/ai-for/voiceover.html">voix off</a>.</p>$t$, $t$https://aitoolfit.ai/media/news/elevenlabs-lipsync-dubbing-2-5.jpg$t$, true);
INSERT INTO news (slug, lang, category, cat_label, cat_color, source, source_url, date, title, summary, body, image_url, published)
VALUES ('elevenlabs-lipsync-dubbing-2-5', 'pt', 'tools', $t$Ferramentas$t$, '#2dd4a0', $t$ElevenLabs$t$, $t$https://elevenlabs.io/docs/changelog$t$, '2026-12-21', $t$A dublagem da ElevenLabs agora canta e ajusta os lábios de quem fala ao novo idioma$t$, $t$O Dubbing v2.5 traduz fala e canto para mais de 90 idiomas e virou o modelo padrão para todos em 21 de dezembro. Um segundo modelo, o Eleven Lipsync, move os lábios da pessoa na tela para acompanhar o novo áudio. Pela API, um minuto em um idioma com sincronização labial sai por $5.50.$t$, $t$<p>Um vídeo traduzido costuma se entregar em dois pontos: as músicas continuam no idioma original e os lábios não batem com as palavras. A <a href="/tools/elevenlabs.html">ElevenLabs</a> lançou em dezembro modelos para os dois problemas. O Dubbing v2.5 foi anunciado em 15 de dezembro, o Eleven Lipsync no dia 17 e, em 21 de dezembro, o v2.5 virou o modelo padrão em todos os espaços de trabalho.</p>
<h2>Dubbing v2.5: fala e músicas juntas</h2>
<p>O modelo trabalha com mais de 90 idiomas. Ele traduz o canto junto com a fala e mantém a melodia, o ritmo e o tom, enquanto a música e os outros sons ficam como estavam. Não é preciso separar a gravação em faixas.</p>
<p>A ElevenLabs diz que, em seus próprios testes, o v2.5 deixou 64% menos trechos sem dublagem do que o v2 e carregou o sotaque do idioma original com frequência 51% menor. Não vimos testes independentes.</p>
<h2>Eleven Lipsync: os lábios acompanham o novo áudio</h2>
<p>Você fornece um vídeo e uma nova faixa de áudio. Ele altera apenas a boca e a parte inferior do rosto, e quem está em silêncio continua como foi filmado. Também funciona sem tradução: dá para trocar uma fala no mesmo idioma se as frases tiverem mais ou menos a mesma duração.</p>
<p>O Lipsync aceita gravações de até 60 minutos em 1080p ou menos, e de até 15 minutos em 4K. Está disponível nos planos pagos.</p>
<h2>Quanto custa</h2>
<p>Preços da API, sem impostos:</p>
<p><strong>Dubbing v2.5:</strong> $2.20 por minuto do original para cada idioma.<br><strong>Lipsync:</strong> $3.30 por minuto até 1080p, $4.95 em 4K.</p>
<p>Pelos nossos cálculos, um minuto em um idioma com sincronização labial custa $5.50 em 1080p ou $7.15 em 4K. Um vídeo de cinco minutos em três idiomas sai por $82.50 em 1080p. Não encontramos quantos créditos o Lipsync consome dentro do app.</p>
<h2>Limites</h2>
<p>— No app, um arquivo pode ter até 1 GB e 180 minutos, com no máximo 32 pessoas falando.<br>— No plano gratuito, o resultado dublado sai com marca d'água.<br>— Você precisa ter os direitos sobre o áudio que envia, inclusive a música.</p>
<h2>O que isso significa para quem traduz vídeos</h2>
<p>Vale a pena pagar pela sincronização labial quando uma pessoa fala para a câmera: cursos, entrevistas, anúncios. Para gravações de tela e narração, a dublagem comum basta e custa menos da metade. Peça a um falante nativo para conferir a tradução antes de publicar, principalmente as músicas.</p>
<p>A <a href="/tools/heygen.html">HeyGen</a> também traduz vídeos com sincronização labial, então teste o mesmo minuto nas duas. Se você só precisa de uma voz, veja a nossa seleção para <a href="/ai-for/voiceover.html">narração</a>.</p>$t$, $t$https://aitoolfit.ai/media/news/elevenlabs-lipsync-dubbing-2-5.jpg$t$, true);
