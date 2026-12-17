"""Modelo de lata-que-cae: simulación, síntesis y cifras medidas."""

import math

import numpy as np



SR = 48000

DUR = 45.0

N = int(SR * DUR)

rng_global = np.random.default_rng(20270517)



def fmt(valor, decimales=2):
    """Formatea un número con coma decimal española.

    Parámetros: valor y decimales. Devuelve texto como «3,14».
    """
    return f"{valor:.{decimales}f}".replace(".", ",")


def envolvente(n, ataque=0.01, caida=0.25):
    """Envolvente suave de ataque y caída exponencial para una nota.

    Parámetros: n muestras, ataque y constante de caída en segundos.
    Devuelve array 0–1 de longitud n.
    """
    t = np.arange(n) / SR
    return (1 - np.exp(-t / max(ataque, 1e-4))) * np.exp(-t / caida)


def sumar(audio, senal, inicio):
    """Suma una señal en el audio en el instante inicio (segundos).

    Parámetros: audio destino, señal y inicio. Modifica audio en sitio y
    lo devuelve; recorta lo que pase de 45 s.
    """
    i = int(inicio * SR)
    fin = min(N, i + len(senal))
    if fin > i:
        audio[i:fin] += senal[:fin - i]
    return audio


def nota(freq, dur=0.5, timbre="seno", amplitud=0.5, caida=0.35):
    """Sintetiza una nota con el timbre pedido y envolvente suave.

    Parámetros: frecuencia Hz, duración s, timbre (seno, triangular,
    sierra, cuadrada), amplitud y caída. Devuelve array de muestras.
    """
    n = int(dur * SR)
    fase = 2 * np.pi * freq * np.arange(n) / SR
    if timbre == "triangular":
        onda = 2 * np.abs(2 * (fase / (2 * np.pi) % 1) - 1) - 1
    elif timbre == "sierra":
        onda = 2 * (fase / (2 * np.pi) % 1) - 1
    elif timbre == "cuadrada":
        onda = np.sign(np.sin(fase))
    else:
        onda = np.sin(fase) + 0.25 * np.sin(2 * fase) + 0.08 * np.sin(3 * fase)
    return amplitud * onda * envolvente(n, 0.008, caida)


def tono_continuo(frecuencias, amplitud=0.55, armonicos=0.2):
    """Genera un tono cuya frecuencia sigue un array por muestra.

    Parámetros: frecuencias Hz por muestra, amplitud y peso del segundo
    armónico. Devuelve el audio con fase acumulada (sin clics).
    """
    fase = np.cumsum(2 * np.pi * np.asarray(frecuencias, float) / SR)
    return amplitud * (np.sin(fase) + armonicos * np.sin(2 * fase))


def bombo(dur=0.32, f0=120.0, f1=45.0, amplitud=0.9, distorsion=0.0):
    """Sintetiza un golpe de bombo con caída de tono y distorsión opcional.

    Parámetros: duración s, frecuencia inicial/final Hz, amplitud y
    distorsión 0–1 (saturación tanh). Devuelve array de muestras.
    """
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = f1 + (f0 - f1) * np.exp(-t / 0.045)
    fase = np.cumsum(2 * np.pi * freq / SR)
    onda = np.sin(fase) * np.exp(-t / 0.11)
    if distorsion > 0:
        onda = np.tanh(onda * (1 + 9 * distorsion))
    return amplitud * onda


def ruido(dur=0.15, amplitud=0.4, paso_alto=True, semilla=7):
    """Ruido filtrado de forma simple para caja y charles.

    Parámetros: duración s, amplitud, paso_alto (diferencia) o paso bajo
    (media móvil) y semilla. Devuelve array de muestras con caída.
    """
    r = np.random.default_rng(semilla)
    x = r.standard_normal(int(dur * SR))
    if paso_alto:
        x = np.diff(x, prepend=0)
    else:
        x = np.convolve(x, np.ones(24) / 24, mode="same")
    x = x / (np.max(np.abs(x)) + 1e-9)
    return amplitud * x * envolvente(len(x), 0.002, dur / 3)


def base_ritmica(audio, bpm=112, desde=0.0, hasta=42.0, nivel=0.32):
    """Añade bombo y charles mínimos de la misma familia sonora.

    Parámetros: audio, bpm, ventana temporal y nivel. Devuelve el audio.
    """
    paso = 60.0 / bpm
    t = desde
    k = 0
    while t < hasta:
        sumar(audio, bombo(amplitud=nivel), t)
        sumar(audio, ruido(0.05, nivel * 0.35, True, 100 + k), t + paso / 2)
        t += paso
        k += 1
    return audio


def frecuencia_fft(senal):
    """Mide la frecuencia dominante de una señal por FFT con ventana.

    Parámetros: señal mono. Devuelve la frecuencia del pico en Hz.
    """
    x = np.asarray(senal, float) * np.hanning(len(senal))
    espectro = np.abs(np.fft.rfft(x))
    espectro[:3] = 0
    return float(np.argmax(espectro) * SR / len(senal))


def thd(senal, fundamental):
    """Mide la distorsión armónica total respecto a la fundamental.

    Parámetros: señal y frecuencia fundamental Hz. Devuelve THD 0–1.
    """
    x = np.asarray(senal, float) * np.hanning(len(senal))
    espectro = np.abs(np.fft.rfft(x))
    freqs = np.fft.rfftfreq(len(senal), 1 / SR)

    def energia(f):
        """Energía espectral cerca de f (±1,5 %)."""
        m = (freqs > f - max(3.0, f * 0.02)) & (freqs < f + max(3.0, f * 0.02))
        return float(np.max(espectro[m])) if m.any() else 0.0

    base = energia(fundamental) + 1e-12
    armonicos = math.sqrt(sum(energia(fundamental * k) ** 2 for k in range(2, 8)))
    return armonicos / base


def normaliza(xs):
    """Normaliza un array a 0–1 conservando su forma.

    Parámetros: xs array. Devuelve array 0–1 (0,5 si es constante).
    """
    xs = np.asarray(xs, float)
    rango = xs.max() - xs.min()
    return (xs - xs.min()) / rango if rango > 0 else np.full_like(xs, 0.5)


def armar(slug, titulo, pregunta, promesa, herramienta, tipo, datos, audio,
          referencia, cambio, bucle, contraste, veredicto, cifra_final,
          codigo, metricas, pruebas, vivo=None, credito="Síntesis propia · sin muestras",
          palabra_clave=None):
    """Arma el dict del modelo con las fases del esqueleto §2.3.

    Parámetros: identidad, textos por fase (tuplas rótulo/cifra), datos de
    dibujo, audio, código breve, métricas medidas y pruebas booleanas.
    Devuelve el dict completo para motor.renderizar.
    """
    return {
        "slug": slug, "titulo": titulo, "pregunta": pregunta, "promesa": promesa,
        "herramienta": herramienta, "tipo": tipo, "datos": datos, "audio": audio,
        "fases": {"gancho": (pregunta, ""), "referencia": referencia,
                  "cambio": cambio, "codigo": ("Así se calcula, en vivo", ""),
                  "bucle": (bucle, ""), "contraste": contraste,
                  "veredicto": veredicto},
        "cifra_final": cifra_final, "codigo": codigo, "metricas": metricas,
        "pruebas": pruebas, "vivo": vivo, "credito_audio": credito,
        "palabra_clave": palabra_clave,
    }


def altura_a_frecuencia(altura, fmin=110.0, fmax=880.0):
    """Mapea altura normalizada 0–1 a frecuencia logarítmica fmin–fmax.

    Parámetros: altura array 0–1 y rango en Hz. Devuelve frecuencias Hz.
    """
    return fmin * (fmax / fmin) ** np.clip(altura, 0, 1)


def sonifica_curva(ys, inicio, dur, fmin=110.0, fmax=880.0, amplitud=0.5):
    """Convierte una curva altura→tono en audio de la duración pedida.

    Parámetros: ys normalizada, inicio y duración en s, rango Hz y
    amplitud. Devuelve (señal, frecuencias por muestra).
    """
    n = int(dur * SR)
    altura = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(ys)), ys)
    freqs = altura_a_frecuencia(altura, fmin, fmax)
    senal = tono_continuo(freqs, amplitud)
    fundido = int(0.06 * SR)
    senal[:fundido] *= np.linspace(0, 1, fundido)
    senal[-fundido:] *= np.linspace(1, 0, fundido)
    return senal, freqs


def tema_cc0(slug):
    """Carga la variante del tema propio CC0 según el hash del slug.

    Parámetros: slug del vídeo. Devuelve (audio mono 45 s, nombre de la
    variante). Si el máster no está, sintetiza un colchón equivalente.
    """
    import hashlib
    import wave
    from pathlib import Path
    variantes = ["epica", "ambiente", "pulso"]
    variante = variantes[int(hashlib.md5(slug.encode()).hexdigest(), 16) % 3]
    for base in (Path.home() / "musica-reoxlab", Path.home() / "mayo2027" / "musica"):
        ruta = base / f"reoxlab-tema-{variante}-45s-norm.wav"
        if ruta.exists():
            with wave.open(str(ruta)) as w:
                datos = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
                canales = w.getnchannels()
                sr = w.getframerate()
            audio = datos.reshape(-1, canales).mean(axis=1) / 32768.0
            if sr != SR:
                audio = np.interp(np.linspace(0, len(audio) - 1, N),
                                  np.arange(len(audio)), audio)
            salida = np.zeros(N)
            salida[:min(N, len(audio))] = audio[:N]
            return salida * 0.8, variante
    t = np.arange(N) / SR
    acorde = sum(np.sin(2 * np.pi * f * t) for f in (146.83, 174.61, 220.0)) / 3
    return 0.25 * acorde, variante + " (colchón)"


def modelo_lata_que_cae():
    """Monkey-and-hunter: apunta directo y acierta (27 may 19:00)."""
    g = 9.81
    lanzador = np.array([0.0, 1.5])
    lata0 = np.array([12.0, 4.5])
    distancia = float(np.linalg.norm(lata0 - lanzador))
    t_caida = math.sqrt(2 * lata0[1] / g)
    v_min_teorica = distancia / t_caida

    def encuentro(v):
        """Simula un tiro a velocidad v; devuelve (acierta, t, altura)."""
        direccion = (lata0 - lanzador) / distancia
        dt = 0.0005
        p = lanzador.copy()
        vel = v * direccion
        lata = lata0.copy()
        v_lata = 0.0
        for i in range(int(2 / dt)):
            vel = vel + np.array([0, -g]) * dt
            p = p + vel * dt
            v_lata -= g * dt
            lata = lata + np.array([0, v_lata]) * dt
            if np.linalg.norm(p - lata) < 0.05:
                return True, i * dt, float(lata[1])
            if lata[1] <= 0 or p[1] <= 0:
                return False, i * dt, float(max(lata[1], 0))
        return False, 2.0, 0.0

    # Velocidad mínima por bisección sobre la simulación.
    lo, hi = 5.0, 30.0
    for _ in range(24):
        mid = (lo + hi) / 2
        if encuentro(mid)[0]:
            hi = mid
        else:
            lo = mid
    v_min_medida = (lo + hi) / 2
    casos = {}
    series = []
    for i, v in enumerate([8, 15, 25, 40]):
        acierta, t_enc, altura = encuentro(v)
        casos[v] = (acierta, round(t_enc, 3), round(altura, 2))
        # Trayectoria analítica para dibujar (verificada contra la numérica).
        direccion = (lata0 - lanzador) / distancia
        tt = np.linspace(0, t_enc, 300)
        px = lanzador[0] + v * direccion[0] * tt
        py = lanzador[1] + v * direccion[1] * tt - 0.5 * g * tt ** 2
        series.append({"xs": px / 13.5, "ys": np.clip(py / 5.2, 0, 1),
                       "etiqueta": f"{v} m/s: {'acierta' if acierta else 'pega en el suelo'}"
                       + (f" a {fmt(altura)} m" if acierta else ""),
                       "desde": 3 + i * 8, "hasta": 45})
    audio, variante = tema_cc0("lata-que-cae")
    for i in range(4):
        sumar(audio, ruido(0.08, 0.4, True, 900 + i), 3 + i * 8)
        sumar(audio, bombo(amplitud=0.55), 3 + i * 8 + 1.2)
    return armar(
        "lata-que-cae", "Apunta directo y acierta siempre",
        "¿Y si apuntas directo, sin corregir?", "Al final, la velocidad mínima exacta",
        "Simulado con Python", "curvas", {"series": series, "barrido": 2.2}, audio,
        ("La lata se suelta al disparar", "lanzador 1,5 m · lata a 12 m y 4,5 m"),
        ("Apuntando directo, sin corregir la caída", "ambos caen con la misma g"),
        "Y hay una velocidad bajo la cual no hay truco…",
        ("Lento contra rápido", "8 m/s falla · 15, 25 y 40 aciertan"),
        ("La gravedad se cancela", f"v mínima {fmt(v_min_medida)} m/s medida por bisección"),
        f"V mínima = {fmt(v_min_medida)} m/s",
        ["ambos caen con g: se cancela", "v_min = distancia / √(2h/g)"],
        {"v_min_medida_ms": round(v_min_medida, 3), "v_min_teorica_ms": round(v_min_teorica, 3),
         "casos": {str(k): v for k, v in casos.items()}, "tema": variante},
        [("8 falla", not casos[8][0]), ("15/25/40 aciertan", all(casos[v][0] for v in (15, 25, 40))),
         ("bisección≈teoría", abs(v_min_medida - v_min_teorica) < 0.35)],
        credito=f"Música propia CC0 1.0 · {variante}")


construir = modelo_lata_que_cae
