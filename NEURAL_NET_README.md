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
| `train_flame_net.py` | Python-Skript zum Trainieren eigener Gewichte |

## So baust du dein eigenes Netz ein

### Option 1: Zufalls-Gewichte verwenden (sofort lauffähig)

Die Gewichte in `flame_net.c` sind mit einem festen Seed initialisiert. Das Netz erzeugt sofort eine organische, nie wiederholende Flamme. **Einfach bauen und flashen:**

```sh
cd flame_master
idf.py build
idf.py -p COM3 flash monitor
```

### Option 2: Eigene Gewichte trainieren (empfohlen)

1. **Python-Skript ausführen** (braucht numpy):
   ```sh
   cd flame_master
   python train_flame_net.py
   ```
   Das erzeugt `flame_weights.h` mit trainierten Gewichten.

2. **Gewichte in flame_net.c einbinden:**
   - Öffne `flame_net.c`
   - Ersetze die Zufalls-Initialisierung (`init_weights()`) durch die trainierten Konstanten aus `flame_weights.h`
   - Oder: `#include "flame_weights.h"` und die Arrays `W1, b1, W2, b2` direkt verwenden

3. **Ziel-Flamme anpassen:**
   - In `train_flame_net.py` die Funktion `target_flame()` editieren
   - Das ist die "gewünschte" Flamme, die das Netz lernen soll
   - Du kannst sie aus einem Video, einer Simulation oder deiner Vorstellung definieren

### Option 3: Netz in Python/TensorFlow trainieren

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
