/* Entzuenden wie eine Fackel: Das fertige Flammenbild wird in den unteren Teil
 * der Flamme gestaucht und waechst von dort auf die volle Hoehe. Reines C. */
#pragma once
#define ZUENDEN_DAUER 2.4f /* Sekunden vom Einschalten bis zur vollen Flamme */

/* Sichtbare Hoehe der Flamme (0..1) zur Zeit t in Sekunden seit dem Einschalten.
 * Ab ZUENDEN_DAUER genau 1. */
float zuenden_hoehe(float t);
/* Staucht eine Spalte auf die Hoehe h. ein[0] ist die unterste LED, n die Zahl
 * der LEDs. ein und aus muessen verschiedene Felder sein. */
void zuenden_spalte(const float *ein, float *aus, int n, float h);
