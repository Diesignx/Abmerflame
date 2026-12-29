#include "zuenden.h"
#include <math.h>

#define PI_F 3.14159265358979f
#define FUNKE 0.30f   /* so lange zuckt nur ein kleines Flaemmchen am Fuss */
#define FUSS 0.09f    /* dessen Hoehe im Verhaeltnis zur ganzen Flamme */

float zuenden_hoehe(float t)
{
    if (t >= ZUENDEN_DAUER) return 1.0f;
    if (t < 0.0f) t = 0.0f;
    if (t < FUNKE) /* faengt Feuer: klein und unruhig */
        return FUSS * (0.75f + 0.25f * sinf(2.0f * PI_F * 11.0f * t));
    float s = (t - FUNKE) / (ZUENDEN_DAUER - FUNKE);
    float weich = s * s * (3.0f - 2.0f * s);              /* erst langsam, dann auflodern, dann beruhigen */
    float zucken = 0.05f * sinf(2.0f * PI_F * 5.0f * t) * sinf(PI_F * s);
    float h = FUSS * 0.75f + (1.0f - FUSS * 0.75f) * weich + zucken;
    return h < 0.04f ? 0.04f : h > 1.0f ? 1.0f : h;
}

void zuenden_spalte(const float *ein, float *aus, int n, float h)
{
    if (h >= 1.0f) {
        for (int r = 0; r < n; r++) aus[r] = ein[r];
        return;
    }
    if (h < 1e-3f) h = 1e-3f;
    /* LED r zeigt den Mittelwert des Flammenstuecks r/h bis (r+1)/h, gemessen in LED-Reihen von unten */
    for (int r = 0; r < n; r++) {
        float a = r / h, b = (r + 1) / h, sum = 0.0f;
        for (int k = (int)a; k < n && k < b; k++) {
            float von = k > a ? (float)k : a, bis = k + 1 < b ? (float)(k + 1) : b;
            if (bis > von) sum += ein[k] * (bis - von);
        }
        aus[r] = sum * h;
    }
}
