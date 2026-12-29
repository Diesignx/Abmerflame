# Eigenes neuronales Netz für die Flamme

Dieses Projekt enthält ein **eigenes, handgeschriebenes neuronales Netz** in C, das die realistische Flamme auf dem ESP32 berechnet. Es läuft ohne externe Bibliotheken direkt auf dem Master.

## Wie das Netz funktioniert

```
Latenter Zustand z[8]  ──►  Feedforward-Netz  ──►  Helligkeit (0..1)
   (wird pro Frame              [z0..z7, x, y, t]
    mit Rauschen +               11 -> 24 (tanh)
    Trägheit aktualisiert)       24 -> 1  (sigmoid)
```

- **Latenter Zustand:** Ein Vektor `z[8]` repräsentiert den "Flammenzustand". Er wird pro Frame mit Rauschen + Trägheit aktualisiert → die Flamme **wiederholt sich nie**.
- **Feedforward-Netz:** Mappt `[z, x, y, t]` auf die Helligkeit jedes Pixels.
- **Flammenprofil:** Das Netz erzeugt die organische Struktur, ein zusätzliches Profil (unten hell, oben auslaufend) gibt die Flammenform.

## Dateien

| Datei | Zweck |
| --- | --- |
| `main/flame_net.h` | Header des Netzes (API) |
| `main/flame_net.c` | Implementierung (Gewichte, Forward-Pass) |
| `main/main.c` | Master-Hauptprogramm (nutzt das Netz) |
| `train_flame_net.py` | Python-Skript: synthetische Ziel-Flamme trainieren |
| `train_flame_from_video.py` | Python-Skript: aus echtem Flammen-Video trainieren |
| `NEURAL_NET_README.md` | Diese Anleitung |

## So baust du dein eigenes Netz ein

### Option 1: Zufalls-Gewichte verwenden (sofort lauffähig)

Die Gewichte in `flame_net.c` sind mit einem festen Seed initialisiert. Das Netz erzeugt sofort eine organische, nie wiederholende Flamme. **Einfach bauen und flashen:**

```sh
cd flame_master
idf.py build
idf.py -p COM3 flash monitor
```

### Option 2: Aus einem echten Flammen-Video trainieren (empfohlen)

Das ist der realistischste Weg. Du nimmst ein echtes Flammen-Video auf und das Netz lernt daraus.

**Schritt 1 – Video besorgen:**
- Eigene Flamme aufnehmen (Handy, Stativ, dunkler Hintergrund, Nahaufnahme einer Kerze/Fackel)
- Oder freies Flammen-Video laden (Pexels, Pixabay, Videvo)
- Tipp: 30 fps, dunkler Hintergrund, gleichmäßige Beleuchtung

**Schritt 2 – Trainieren:**
```sh
pip install opencv-python numpy
cd flame_master
python train_flame_from_video.py --video flame.mp4 --epochs 300
```
Das erzeugt `flame_weights.h` mit den trainierten Gewichten.

**Schritt 3 – Gewichte in flame_net.c einbinden:**

Öffne `flame_net.c` und ersetze die Zufalls-Initialisierung durch die trainierten Gewichte. Am einfachsten:

1. Kopiere `flame_weights.h` nach `flame_master/main/`
2. In `flame_net.c`:
   - Füge `#include "flame_weights.h"` hinzu
   - Ersetze die `init_weights()`-Funktion, sodass sie die Konstanten aus `flame_weights.h` verwendet:

```c
#include "flame_weights.h"

static void init_weights(void)
{
    if (s_weights_ready) return;
    /* Konstanten aus flame_weights.h direkt verwenden */
    memcpy(&W1[0][0], W1_const, sizeof(W1_const));
    memcpy(b1, b1_const, sizeof(b1_const));
    memcpy(&W2[0][0], W2_const, sizeof(W2_const));
    memcpy(b2, b2_const, sizeof(b2_const));
    s_weights_ready = 1;
}
```

**Hinweis:** Die exportierten Arrays in `flame_weights.h` heißen `W1`, `b1`, `W2`, `b2`. Benenne sie in `W1_const` usw. um, um Namenskonflikte mit den `static float W1[...]` in `flame_net.c` zu vermeiden.

### Option 3: Synthetische Ziel-Flamme trainieren

```sh
cd flame_master
python train_flame_net.py
```
Trainiert mit einer definierten Ziel-Flamme (in `target_flame()` anpassbar).

### Option 4: In TensorFlow/PyTorch trainieren

Für ein größeres/komplexeres Netz (z. B. ein RNN oder ein größeres Feedforward-Netz):

1. Trainiere in TensorFlow/PyTorch mit der gleichen Architektur (11→24→1).
2. Exportiere die Gewichte als float-Arrays.
3. Ersetze `W1, b1, W2, b2` in `flame_net.c`.

## Netz-Parameter anpassen

In `flame_net.c`:

| Parameter | Wert | Bedeutung |
| --- | --- | --- |
| `N_IN` | 11 | Eingabegröße (z0..z7, x, y, t) |
| `N_HID` | 24 | Größe der versteckten Schicht |
| `decay` | 0.995 | Trägheit des latenten Zustands (näher an 1 = träger) |
| `scale` | 0.12 | Rausch-Stärke (größer = wilderes Flackern) |

## Wichtig

- Das Netz läuft auf dem **Master** (ESP32-S3). Die Slaves empfangen nur die fertigen Frames per SPI.
- Die Flammenform (Profil) wird in `flame_net_pixel()` auf das Netz-Ergebnis aufgeprägt. Du kannst das Profil anpassen, um die Flammenform zu verändern.
- Für eine noch realistischere Flamme: Trainiere das Netz mit echten Flammen-Videos (als Ziel-Frames).
