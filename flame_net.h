/*
 * flame_net.h – eigenes neuronales Netz für die realistische Flamme.
 *
 * Architektur (latent-space Feedforward):
 *   - Latenter Zustand z[8] repräsentiert den "Flammenzustand".
 *   - Pro Frame wird z mit Rauschen + Trägheit aktualisiert (nie wiederholend).
 *   - Ein Feedforward-Netz mappt [z0..z7, x, y, t] auf die Helligkeit (0..1).
 *
 *   Eingabe:  11 Werte  [z0..z7, x/8, y/47, t]
 *   Schicht 1: 11 -> 24 (tanh)
 *   Ausgabe:  24 -> 1   (sigmoid)  -> Helligkeit 0..1
 *
 * Die Gewichte sind mit einem festen Seed deterministisch initialisiert.
 * Du kannst sie durch trainierte Gewichte ersetzen (siehe flame_net.c).
 */
#pragma once

#include <stdint.h>

/* Latenter Zustand des Netzes. */
#define FLAME_NET_LATENT 8

typedef struct {
    float z[FLAME_NET_LATENT];
} flame_net_state_t;

/* Initialisiert den Zustand (alle z = 0). */
void flame_net_init(flame_net_state_t *s);

/* Aktualisiert den latenten Zustand mit Rauschen + Trägheit.
 * dt = Sekunden seit dem letzten Frame. */
void flame_net_update(flame_net_state_t *s, float dt);

/* Berechnet die Helligkeit (0..1) eines Pixels.
 * x = 0..8, y = 0..47 (0 oben, 47 unten), t = Zeit in Sekunden. */
float flame_net_pixel(const flame_net_state_t *s, int x, int y, float t);
