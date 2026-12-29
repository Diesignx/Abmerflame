/* Flamme aus dem neuronalen Netz. Reines C, laeuft auch auf dem PC. */
#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef struct {
    int n;           /* Zahl der Punkte */
    int8_t *tab;     /* Gewichte der letzten Schicht je Punkt */
    float *s, *c;    /* Skala der Gewichte und Grundwert je Punkt */
} flame_t;

/* x: -1..1 (links..rechts), y: 0..1 (unten..oben), d: -1 vorne, 0 Mitte, 1 hinten
 * dy: Reihenabstand der LEDs auf der y-Skala. Groebere Raster werden darueber gemittelt. */
bool flame_init(flame_t *f, int n, const float *x, const float *y, const float *d, float dy, uint32_t seed);
/* Naechstes Bild, 24 pro Sekunde. */
void flame_step(void);
/* Helligkeit 0..1 der Punkte von..bis-1 fuer das aktuelle Bild. */
void flame_render(const flame_t *f, float *out, int von, int bis);
/* Dasselbe fuer das Bild, das alt Schritte zurueckliegt (0..FLAME_ALT-1).
 * Damit zeigen mehrere Seiten dieselbe Flamme leicht zeitversetzt. */
#define FLAME_ALT 16
void flame_render_alt(const flame_t *f, float *out, int von, int bis, int alt);

/* Nur fuer Tests */
void flame_set_state(const float *z);
