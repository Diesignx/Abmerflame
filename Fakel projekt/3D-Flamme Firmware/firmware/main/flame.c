#include "flame.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include "flame_weights.h"

#define PI_F 3.14159265358979f
static float s_z[FLAME_NZ];
static uint32_t s_rng = 1;
static int16_t s_h[FLAME_ALT][FLAME_NH]; /* Ausgang der versteckten Schicht, Q11, die letzten Bilder */
static int s_kopf;                       /* Platz des neuesten Bildes */

static float uniform(void)
{
    s_rng ^= s_rng << 13; s_rng ^= s_rng >> 17; s_rng ^= s_rng << 5;
    return ((s_rng >> 8) + 0.5f) / 16777216.0f;
}

static float normal(void)
{
    return sqrtf(-2.0f * logf(uniform())) * cosf(2.0f * PI_F * uniform());
}

static int klemme(int v, int max) { return v < 0 ? 0 : v > max ? max : v; }

bool flame_init(flame_t *f, int n, const float *x, const float *y, const float *d, float dy, uint32_t seed)
{
    f->n = n;
    f->tab = malloc((size_t)n * FLAME_NH);
    f->s = malloc(sizeof(float) * n);
    f->c = malloc(sizeof(float) * n);
    if (!f->tab || !f->s || !f->c) return false;
    s_rng = seed ? seed : 1;
    int teile = (int)lrintf(dy * FLAME_H);
    if (teile < 1) teile = 1;
    for (int i = 0; i < n; i++) {
        /* LED liegt zwischen vier Rasterpunkten: deren Gewichte linear mischen */
        float a[FLAME_NH] = {0}, c = 0, px = x[i] * FLAME_W * 0.5f + (FLAME_W - 1) * 0.5f;
        int e = klemme((int)lrintf(d[i] + 1.0f), FLAME_D - 1);
        for (int t = 0; t < teile; t++) {
            float py = (1.0f - y[i]) * FLAME_H - 0.5f + t - (teile - 1) * 0.5f;
            int x0 = (int)floorf(px), y0 = (int)floorf(py);
            for (int q = 0; q < 4; q++) {
                float wx = q & 1 ? px - x0 : 1.0f - (px - x0), wy = q & 2 ? py - y0 : 1.0f - (py - y0);
                int p = (e * FLAME_H + klemme(y0 + (q >> 1), FLAME_H - 1)) * FLAME_W + klemme(x0 + (q & 1), FLAME_W - 1);
                float w = wx * wy / teile, s = w * W_S[p];
                for (int h = 0; h < FLAME_NH; h++) a[h] += s * W_V[p * FLAME_NH + h];
                c += w * W_C[p];
            }
        }
        float max = 1e-6f;
        for (int h = 0; h < FLAME_NH; h++) max = fmaxf(max, fabsf(a[h]));
        f->s[i] = max / 127.0f / 2048.0f;
        for (int h = 0; h < FLAME_NH; h++) f->tab[i * FLAME_NH + h] = (int8_t)lrintf(a[h] * 127.0f / max);
        f->c[i] = c;
    }
    memset(s_z, 0, sizeof s_z);
    for (int i = 0; i < 60; i++) flame_step();
    return true;
}

static void versteckte_schicht(void)
{
    s_kopf = (s_kopf + 1) % FLAME_ALT;
    int16_t *s_neu = s_h[s_kopf];
    for (int h = 0; h < FLAME_NH; h++) {
        float a = W_B[h];
        for (int k = 0; k < FLAME_NZ; k++) a += s_z[k] * W_Z[k * FLAME_NH + h];
        s_neu[h] = (int16_t)lrintf(2048.0f * tanhf(a));
    }
}

void flame_set_state(const float *z)
{
    memcpy(s_z, z, sizeof s_z);
    versteckte_schicht();
}

void flame_step(void)
{
    float e[FLAME_NZ], neu[FLAME_NZ];
    for (int i = 0; i < FLAME_NZ; i++) e[i] = normal();
    for (int i = 0; i < FLAME_NZ; i++) {
        float a = 0;
        for (int k = 0; k < FLAME_NZ; k++) a += W_A[i * FLAME_NZ + k] * s_z[k];
        for (int k = 0; k <= i; k++) a += W_L[i * FLAME_NZ + k] * e[k];
        /* Begrenzung haelt die Flamme im gelernten Bereich, sie geht nie fast aus */
        neu[i] = a > 2.5f ? 2.5f : a < -2.5f ? -2.5f : a;
    }
    memcpy(s_z, neu, sizeof s_z);
    versteckte_schicht();
}

void flame_render(const flame_t *f, float *out, int von, int bis) { flame_render_alt(f, out, von, bis, 0); }

void flame_render_alt(const flame_t *f, float *out, int von, int bis, int alt)
{
    const int8_t *t = f->tab + von * FLAME_NH;
    const int16_t *s = s_h[(s_kopf + FLAME_ALT - klemme(alt, FLAME_ALT - 1)) % FLAME_ALT];
    for (int i = von; i < bis; i++, t += FLAME_NH) {
        int32_t sum = 0;
        for (int h = 0; h < FLAME_NH; h++) sum += s[h] * t[h];
        out[i] = 1.0f / (1.0f + expf(-(sum * f->s[i] + f->c[i])));
    }
}
