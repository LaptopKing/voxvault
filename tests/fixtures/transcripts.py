# -*- coding: utf-8 -*-
"""
Organic Multilingual Conversational Dataset for ASR/SLM Benchmarking.
Contains realistic messy conversational transcripts:
- Phone Call (Client negotiation, deadlines)
- Team Meeting (Multi-speaker project sync)
- Brainstorming / Thinking Session with others
- Loud Thinking by Myself (Stream-of-consciousness, self-corrections, wandering)
Languages: Hungarian, English, German, Spanish.
"""

BENCHMARK_SAMPLES = [
    # -------------------------------------------------------------
    # 1. HUNGARIAN: Loud Thinking by Myself (Hangos gondolkodás / monológ)
    # -------------------------------------------------------------
    {
        "id": "hu_loud_thinking",
        "language": "hu",
        "title": "Magyar Hangos Gondolkodás - Offline Architektúra Tervezés",
        "scenario": "loud_thinking",
        "transcript": """
Na szóval, nézzük csak ezt a helyzetet... Ha tényleg teljesen lokálisan akarom futtatni ezt a hangrögzítőt a telefonon, akkor az alapvető szűk keresztmetszet a memória lesz. Nem engedhetem meg, hogy egy 7B-s vagy akár egy 3B-s modell fusson a háttérben, mert az iOS Jetsam azonnal kilövi a folyamatot, és a telefon is felmelegedne a zsebemben.
Várjunk csak... mi lenne, ha a VAD detektálna 8-10 másodperc csendet, és csak utána ébredne fel a feldolgozó motor? Igen! Ez sokkal tisztább.
Viszont kelleni fog egy normális Markmap vizualizáció is a gondolattérképhez. A Markmap ugye sima Markdownból épít SVG fát, szóval nem kell grafikát generálni, elég ha a modell vagy a regex parser egy háromszintű címsor-listát köp ki: főkategória, alkategória, részletek.
Mit kell elintéznem holnap?
Először is: le kell tesztelnem a Qwen 0.5B-t és a SmolLM2-t, hogy megnézzem a magyar nyelvű szövegértésüket. Kíváncsi vagyok, hogy a magyar ragozást és a kontextust mennyire bírják elrontani vagy megérteni.
Másodszor: meg kell írnom egy prototípust az Opus tömörítésre, mondjuk 20 kbps bitrátával. Nem kell FLAC, a FLAC teljesen felesleges ide, csak enné a tárhelyet.
Harmadszor: péntekig össze kell raknom a Cephalo plugin specifikációját, hogy a napi összefoglalók automatikusan bekerüljenek a Cephalo memóriába.
Jó, szerintem ez az irány a járható út, nem szabad túlbonyolítani.
""",
        "expected_action_items": [
            "Tesztelni a Qwen 0.5B és SmolLM2 magyar nyelvű szövegértését",
            "Megírni egy prototípust Opus tömörítésre 20 kbps bitrátával",
            "Péntekig összerakni a Cephalo plugin specifikációját"
        ],
        "expected_core_themes": [
            "Lokális futtatás és memória korlátok (iOS Jetsam)",
            "VAD csend detektálás és szakaszos feldolgozás",
            "Markmap SVG gondolattérkép Markdown hierarchiából",
            "Opus tömörítés vs FLAC"
        ]
    },

    # -------------------------------------------------------------
    # 2. HUNGARIAN: Phone Call (Telefonbeszélgetés megbízóval)
    # -------------------------------------------------------------
    {
        "id": "hu_phone_call",
        "language": "hu",
        "title": "Magyar Telefonbeszélgetés - Ügyfélegyeztetés és Határidők",
        "scenario": "phone_call",
        "transcript": """
- Szia Tamás, köszi hogy visszahívtál! Megkaptuk a specifikációt az új belső tudásbázishoz.
- Szia Gábor! Igen, átfutottam a PDF-et a vonaton. Alapvetően rendben van, de a biztonsági fejezetnél van két kritikus pont, amiről beszélnünk kell.
- Mondjad csak, hallgatlak!
- Az egyik, hogy a vezetőség semmilyen felhős API-t nem engedélyez. Se OpenAI, se Anthropic. Mindennek a helyi szerveren vagy az ügyintézők gépein kell lefutnia. A másik pedig a hangfelvételek kérdése: az ügyfélszolgálatos beszélgetésekből kell automatikus hívás-összefoglaló és teendőlista, de a hangfájlokat a tranzakció lezárása után azonnal törölni kell az adatvédelmi audit miatt.
- Értem, ezt meg tudjuk oldani. Lokális Whisper modellt teszünk be a beérkező hangokra, a kivonatolást pedig egy kisebb SLM fogja csinálni. Mennyi időnk van a demóra?
- Csütörtök délután 3-ig kellene egy működő prototípus a staging környezetben, hogy a pénteki igazgatósági ülésen meg tudjam mutatni. Meg tudjátok csinálni?
- Igen, ha hétfő reggelig átkülditek a teszt hangmintákat és a meglévő adatbázis sémát.
- Rendben! Holnap reggel 9-ig átküldöm a sémát és három anonimizált hívásfelvételt. Tiéd a pálya!
- Szuper, akkor csütörtök 15:00-kor demózunk. Köszi, szia!
- Köszi szépen, szia!
""",
        "expected_action_items": [
            "Tamás: Holnap reggel 9-ig átküldeni a sémát és a 3 anonimizált hívásfelvételt",
            "Gábor csapata: Csütörtök délután 15:00-ig működő prototípust szállítani a staging környezetbe",
            "Biztosítani, hogy hangfájlok a tranzakció után azonnal törlődjenek (adatvédelem)"
        ],
        "expected_core_themes": [
            "Adatvédelem és felhőmentes lokális infrastruktúra követelmény",
            "Hangfelvételek azonnali törlése tranzakció után",
            "Lokális Whisper és SLM alapú kivonatolás",
            "Csütörtöki igazgatósági demó előkészítése"
        ]
    },

    # -------------------------------------------------------------
    # 3. ENGLISH: Technical Team Meeting (Architektúra és Sprint Sync)
    # -------------------------------------------------------------
    {
        "id": "en_meeting",
        "language": "en",
        "title": "English Architecture Sync - Offline Mobile Note Taker",
        "scenario": "meeting",
        "transcript": """
Alex: Alright team, let's lock down the architecture for our on-device capture pipeline. We have 20 minutes before the sprint planning cut-off.
Sarah: So the main contention point was whether we use SQLite with sqlite-vec or spin up a dedicated embedded vector store like Chroma or LanceDB.
Marcus: I ran benchmarks yesterday on an older 4GB Android device. Chroma's Python daemon overhead took over 180MB baseline memory just staying alive. SQLite with the sqlite-vec extension in C took barely 4MB RAM, and hybrid FTS5 full-text queries finished in 3 milliseconds.
Sarah: That's a no-brainer then. We stick strictly to SQLite with FTS5 and sqlite-vec. What about the embedding model?
Alex: We should standardize on all-MiniLM-L6-v2 for English and paraphrase-multilingual-MiniLM for multilingual support. It's only 23MB quantized to int8.
Marcus: Agreed. Now on action items: Alex, can you implement the audio ring buffer in native Swift and Kotlin by Wednesday?
Alex: Yes, I'll have the background audio recorder outputting 20kbps Opus chunks ready for testing by Wednesday noon.
Sarah: I will take the Markmap SVG integration. I'll write a lightweight HTML/JS wrapper that takes our Markdown tree and renders the interactive SVG inside a native WebView. I'll finish that by Thursday morning.
Marcus: Great, and I'll optimize the Qwen 0.5B prompt template to guarantee deterministic Markdown heading output for Sarah's renderer. Let's sync back on Thursday at 2 PM.
""",
        "expected_action_items": [
            "Alex: Implement native background audio ring buffer (20kbps Opus) in Swift and Kotlin by Wednesday noon",
            "Sarah: Build Markmap SVG wrapper inside native WebView by Thursday morning",
            "Marcus: Optimize Qwen 0.5B prompt template for deterministic Markdown heading output",
            "Team: Sync back on Thursday at 2 PM"
        ],
        "expected_core_themes": [
            "Database selection: SQLite + sqlite-vec + FTS5 over Chroma/LanceDB",
            "Embedding model: all-MiniLM-L6-v2 (23MB int8)",
            "Opus 20kbps audio buffer",
            "Markmap SVG mind map rendering pipeline"
        ]
    },

    # -------------------------------------------------------------
    # 4. GERMAN: Collaborative Thinking Session (Gemeinsames Brainstorming)
    # -------------------------------------------------------------
    {
        "id": "de_brainstorming",
        "language": "de",
        "title": "Deutsches Brainstorming - Energieeffiziente KI für Edge-Geräte",
        "scenario": "thinking_session",
        "transcript": """
Lukas: Ich habe mir noch einmal Gedanken über den Energieverbrauch gemacht. Wenn wir Sprachmodelle auf älteren Smartphones betreiben wollen, dürfen wir die GPU überhaupt nicht dauerhaft ansprechen.
Elena: Ganz genau. Bei Apple-Geräten wie dem iPhone XR müssen wir direkt über die Apple Neural Engine mit Core ML gehen. Aber was machen wir auf älteren Android-Smartphones ohne NPU?
Lukas: Dort ist die CPU mit ARM NEON-Befehlssätzen die einzige verlässliche Option. Wenn wir beispielsweise SenseVoice-Small von Sherpa-ONNX verwenden, liegt die CPU-Last bei unter 15 Prozent, weil das Modell extrem kompakt ist.
Elena: Das klingt vielversprechend. Und für die Strukturierung der Notizen? Reicht ein 0.5B Modell oder sollten wir auf regelbasierte Algorithmen setzen?
Lukas: Ich denke, eine Kombination ist am besten. Wir können TextRank für die Extraktion von Schlüsselwörtern nutzen, aber für die Umformulierung in eine saubere Mindmap liefert Qwen 2.5 0.5B oder SmolLM2 viel lesbarere Ergebnisse als reine Schlagworte.
Elena: Lass uns das aufteilen: Ich erstelle bis Freitag einen Prototyp mit Sherpa-ONNX auf einem alten Samsung Galaxy A10.
Lukas: Perfekt, und ich messe den Akkuverbrauch und die Temperatur über einen 4-Stunden-Dauertest bis Montag.
""",
        "expected_action_items": [
            "Elena: Erstellung eines Prototyps mit Sherpa-ONNX auf Samsung Galaxy A10 bis Freitag",
            "Lukas: Messung von Akkuverbrauch und Temperatur über einen 4-Stunden-Dauertest bis Montag"
        ],
        "expected_core_themes": [
            "Energieeffizienz und Vermeidung von dauerhafter GPU-Nutzung",
            "Apple Neural Engine (ANE) vs. ARM NEON auf Android ohne NPU",
            "Sherpa-ONNX (SenseVoice-Small) für Low-End Android",
            "Kombination aus TextRank und 0.5B SLM für Mindmap-Generierung"
        ]
    },

    # -------------------------------------------------------------
    # 5. SPANISH: Loud Thinking / Solo Planning (Pensando en voz alta)
    # -------------------------------------------------------------
    {
        "id": "es_loud_thinking",
        "language": "es",
        "title": "Español Pensamiento en Voz Alta - Estrategia de Privacidad y Búsqueda",
        "scenario": "loud_thinking",
        "transcript": """
A ver, repasemos la lógica del sistema de búsqueda... No quiero depender de ninguna conexión a internet cuando esté en el tren o en un avión. La búsqueda semántica tiene que ser instantánea.
Si uso SQLite con FTS5, tengo búsqueda por palabras clave en milisegundos. Pero si digo 'conversación sobre dinero' y en la nota dije 'presupuesto de marketing', FTS5 no lo va a encontrar. Por eso necesito un modelo de embedding multilingüe.
El modelo paraphrase-multilingual-MiniLM pesa apenas unos 50 megabytes. Puede generar los vectores localmente en menos de diez milisegundos por cada fragmento de audio.
Entonces, ¿cuál es el plan para mañana?
Primero: Tengo que compilar la extensión sqlite-vec en mi entorno local antes del mediodía.
Segundo: Debo crear una prueba unitaria para verificar que una búsqueda en español encuentre notas relacionadas conceptualmente aunque no compartan las mismas palabras exactas.
Tercero: Para el viernes, necesito asegurar que el renderizado de Markmap no bloquee la interfaz de usuario en teléfonos lentos; tal vez deba ejecutarlo en un hilo secundario o en un Web Worker.
Listo, el enfoque es claro. Privacidad absoluta, cero servidores externos.
""",
        "expected_action_items": [
            "Compilar la extensión sqlite-vec en el entorno local antes del mediodía",
            "Crear prueba unitaria para búsqueda semántica conceptual en español",
            "Optimizar el renderizado de Markmap con Web Workers para el viernes"
        ],
        "expected_core_themes": [
            "Búsqueda 100% offline sin conexión a internet",
            "Búsqueda híbrida: FTS5 para palabras clave + MiniLM multilingüe para semántica",
            "Compilación de sqlite-vec local",
            "Optimización de UI de Markmap en hilos secundarios"
        ]
    }
]
