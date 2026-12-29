/*
 * flame_net.c – Implementierung des neuronalen Netzes für die Flamme.
 *
 * Die Gewichte sind mit einem deterministischen Zufallsgenerator (LCG) und
 * festem Seed initialisiert, sodass das Netz reproduzierbar ist und eine
 * organische, nie wiederholende Flamme erzeugt.
 *
 * Um dein eigenes trainiertes Netz einzusetzen:
 *   1. Trainiere ein Netz (z. B. in Python/TensorFlow) mit gleicher Architektur.
 *   2. Exportiere die Gewichte als float-Arrays.
 *   3. Ersetze W1, b1, W2, b2 unten.
 */
#include "flame_net.h"

#include <math.h>
#include <stdint.h>

/* ------------------------------------------------------------------ */
/* Netz-Dimensionen                                                    */
/* ------------------------------------------------------------------ */
#define N_IN   11   /* z0..z7, x, y, t */
#define N_HID  24   /* versteckte Schicht */
#define N_OUT  1    /* Helligkeit */

/* ------------------------------------------------------------------ */
/* Deterministischer Zufallsgenerator (LCG) für die Gewichts-Init      */
/* ------------------------------------------------------------------ */
static uint32_t s_seed = 12345u;

static float rand_unit(void)
{
    /* LCG: x = (a*x + c) mod m */
    s_seed = s_seed * 1664525u + 1013904223u;
    return (float)((s_seed >> 8) & 0xFFFF) / 65535.0f;  /* 0..1 */
}

/* ------------------------------------------------------------------ */
/* Gewichte (deterministisch initialisiert)                            */
/* ------------------------------------------------------------------ */
static float W1[N_IN][N_HID];
static float b1[N_HID];
static float W2[N_HID][N_OUT];
static float b2[N_OUT];
static int s_weights_ready = 0;

static void init_weights(void)
{
    if (s_weights_ready) {
        return;
    }
    /* Xavier-ähnliche Initialisierung: skaliere mit 1/sqrt(fan_in). */
    float s1 = 1.0f / sqrtf((float)N_IN);
    float s2 = 1.0f / sqrtf((float)N_HID);

    for (int i = 0; i < N_IN; i++) {
        for (int j = 0; j < N_HID; j++) {
            W1[i][j] = (rand_unit() * 2.0f - 1.0f) * s1;
        }
    }
    for (int j = 0; j < N_HID; j++) {
        b1[j] = (rand_unit() * 2.0f - 1.0f) * s1;
    }
    for (int j = 0; j < N_HID; j++) {
        for (int k = 0; k < N_OUT; k++) {
            W2[j][k] = (rand_unit() * 2.0f - 1.0f) * s2;
        }
    }
    for (int k = 0; k < N_OUT; k++) {
        b2[k] = (rand_unit() * 2.0f - 1.0f) * s2;
    }
    s_weights_ready = 1;
}

/* ------------------------------------------------------------------ */
/* Aktivierungen                                                       */
/* ------------------------------------------------------------------ */
static inline float tanh_act(float x)
{
    return tanhf(x);
}

static inline float sigmoid(float x)
{
    return 1.0f / (1.0f + expf(-x));
}

/* ------------------------------------------------------------------ */
/* Öffentliche API                                                     */
/* ------------------------------------------------------------------ */

void flame_net_init(flame_net_state_t *s)
{
    init_weights();
    for (int i = 0; i < FLAME_NET_LATENT; i++) {
        s->z[i] = 0.0f;
    }
}

void flame_net_update(flame_net_state_t *s, float dt)
{
    /* Trägheit + Rauschen: z = z*decay + noise*scale.
     * decay < 1 zieht den Zustand Richtung 0, noise hält ihn lebendig. */
    const float decay = 0.995f;
    const float scale = 0.12f;
    for (int i = 0; i < FLAME_NET_LATENT; i++) {
        /* Deterministisches Rauschen aus einer Sinus-Kombination,
         * damit es auf dem ESP32 ohne echten RNG reproduzierbar ist. */
        float noise = sinf(s->z[i] * 3.7f + i * 1.3f) * 0.5f
                    + sinf(s->z[i] * 1.9f + i * 0.7f) * 0.5f;
        s->z[i] = s->z[i] * decay + noise * scale * dt * 30.0f;
        /* Begrenzen, damit das Netz nicht explodiert. */
        if (s->z[i] > 1.0f) s->z[i] = 1.0f;
        if (s->z[i] < -1.0f) s->z[i] = -1.0f;
    }
}

float flame_net_pixel(const flame_net_state_t *s, int x, int y, float t)
{
    /* Eingabevektor: [z0..z7, x/8, y/47, t] */
    float in[N_IN];
    for (int i = 0; i < FLAME_NET_LATENT; i++) {
        in[i] = s->z[i];
    }
    in[FLAME_NET_LATENT + 0] = (float)x / 8.0f;      /* 0..1 */
    in[FLAME_NET_LATENT + 1] = (float)y / 47.0f;     /* 0 oben .. 1 unten */
    in[FLAME_NET_LATENT + 2] = t;                    /* Zeit */

    /* Schicht 1: 11 -> 24 (tanh) */
    float h[N_HID];
    for (int j = 0; j < N_HID; j++) {
        float acc = b1[j];
        for (int i = 0; i < N_IN; i++) {
            acc += in[i] * W1[i][j];
        }
        h[j] = tanh_act(acc);
    }

    /* Ausgabe: 24 -> 1 (sigmoid) */
    float out = b2[0];
    for (int j = 0; j < N_HID; j++) {
        out += h[j] * W2[j][0];
    }
    float v = sigmoid(out);

    /* Flammenprofil aufprägen: unten hell, oben auslaufend.
     * Das Netz erzeugt die organische Struktur, das Profil die Form. */
    float ny = (float)y / 47.0f;
    float profile = powf(ny, 1.4f);
    v *= profile;

    if (v > 1.0f) v = 1.0f;
    if (v < 0.0f) v = 0.0f;
    return v;
}
