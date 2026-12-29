/* Lage und Verdrahtung der LEDs. Muss zu kicad/led-zuordnung.csv passen. */
#pragma once
#include <stdint.h>
#define MOD_W 9
#define MOD_H 16
#define MOD_LEDS (MOD_W * MOD_H)

/* Stelle im PWM-Block (0..143) fuer Spalte x (0 = links), Reihe y (0 = oben).
 * Registeradresse im Treiber = Stelle + 1. */
int layout_index(int x, int y);
/* Lage der LED auf dem Modul in mm. variante: 0 = A, 1 = B, 2 = C. */
void layout_pos_mm(int variante, int x, int y, float *mm_x, float *mm_y);
