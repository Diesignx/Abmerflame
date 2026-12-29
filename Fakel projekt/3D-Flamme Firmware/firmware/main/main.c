/* Flammen-Lampe: Flamme, Entzuenden und Testprogramme.
 * Einschalten ueber Hauptschalter oder Netzteil: Die Flamme entzuendet sich wie eine Fackel.
 * Taster im Gehaeuse: Lampe aus -> Druck schaltet sofort ein (mit Entzuenden);
 *                     Lampe an  -> kurz = aus, halten = naechste Helligkeit.
 * Taster BOOT auf dem Board: kurz = naechstes Programm, halten = naechste Helligkeit.
 * Die Helligkeit bleibt auch ohne Strom gespeichert. */
#include <math.h>
#include <string.h>
#include "driver/gpio.h"
#include "esp_log.h"
#include "esp_random.h"
#include "esp_timer.h"
#include "flame.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "is31fl3743b.h"
#include "layout.h"
#include "nvs.h"
#include "nvs_flash.h"
#include "zuenden.h"

#define FPS_AUS 120          /* Ausgabe je Sekunde (mit Zwischenstufen) */
#define TEILER 5             /* jedes 5. Mal ein neues Flammenbild: 24/s, dazwischen ueberblenden */
#define GAMMA 2.0f
#define VERSTAERKUNG 1.15f
#define VERSION "0.6"

static const char *TAG = "flamme";
/* Die Tabelle ist nach Ketten geordnet, in jeder Kette von unten (segment 0) nach oben. */
typedef struct { int cs, kette, segment; } modul_t;
#if CONFIG_FLAMME_VOLL || CONFIG_FLAMME_RUNDUM
/* Drei Ketten zu je drei Modulen */
#define NSEG 3
static const modul_t MODULE[] = {{4, 0, 0}, {5, 0, 1}, {6, 0, 2}, {7, 1, 0}, {8, 1, 1}, {15, 1, 2}, {16, 2, 0}, {17, 2, 1}, {18, 2, 2}};
#elif CONFIG_FLAMME_SECHS
/* Zwei Ketten zu je drei Modulen, Ruecken an Ruecken. Kette 3 gibt es nicht, GPIO 16, 17, 18 bleiben frei */
#define NSEG 3
static const modul_t MODULE[] = {{4, 0, 0}, {5, 0, 1}, {6, 0, 2}, {7, 1, 0}, {8, 1, 1}, {15, 1, 2}};
#elif CONFIG_FLAMME_KETTE
/* Eine Kette mit drei Modulen: zum Pruefen jeder Kette auf dem Tisch, bevor sie eingebaut wird */
#define NSEG 3
static const modul_t MODULE[] = {{4, 0, 0}, {5, 0, 1}, {6, 0, 2}};
#elif CONFIG_FLAMME_TISCH
/* Tischfeuer: drei Seiten mit je einem Modul, angeschlossen wie das unterste Modul jeder Kette */
#define NSEG 1
static const modul_t MODULE[] = {{4, 0, 0}, {7, 1, 0}, {16, 2, 0}};
#elif CONFIG_FLAMME_ZWEI
/* Zwei Module Ruecken an Ruecken, angeschlossen wie das unterste Modul von Kette 1 und Kette 2. GPIO 16 bleibt frei */
#define NSEG 1
static const modul_t MODULE[] = {{4, 0, 0}, {7, 1, 0}};
#else
#define NSEG 1
static const modul_t MODULE[] = {{4, 0, 0}};
#endif
#if CONFIG_FLAMME_VOLL
#define TIEFE 1    /* die Ketten stehen hintereinander: A vorne, B in der Mitte, C hinten */
#define VERSATZ 0
#define SPIEGELN 0
#elif CONFIG_FLAMME_ZWEI || CONFIG_FLAMME_SECHS
#define TIEFE 0
#define VERSATZ 0  /* beide Seiten zeigen dasselbe Bild zur selben Zeit */
#define SPIEGELN 1 /* Kette 2 zeigt es seitenverkehrt: eine Flamme, von vorn und von hinten gesehen */
#else
#define TIEFE 0    /* jede Kette zeigt die ganze Flamme, gleich hell */
#define VERSATZ 5  /* Bilder Zeitversatz von Seite zu Seite (24 Bilder = 1 s) */
#define SPIEGELN 0
#endif
#ifndef CONFIG_FLAMME_VARIANTE
#define CONFIG_FLAMME_VARIANTE 0
#endif
/* Name des Aufbaus fuer die Startmeldung: So laesst sich am Board ablesen, welche Datei aufgespielt ist */
#if CONFIG_FLAMME_VOLL
#define AUFBAU "neun Module hintereinander"
#elif CONFIG_FLAMME_RUNDUM
#define AUFBAU "neun Module rundum"
#elif CONFIG_FLAMME_SECHS
#define AUFBAU "sechs Module Ruecken an Ruecken"
#elif CONFIG_FLAMME_KETTE
#define AUFBAU "eine Kette mit drei Modulen"
#elif CONFIG_FLAMME_TISCH
#define AUFBAU "drei Module rundum"
#elif CONFIG_FLAMME_ZWEI
#define AUFBAU "zwei Module Ruecken an Ruecken"
#else
#define AUFBAU "Testmodul"
#endif
#define NMOD ((int)(sizeof MODULE / sizeof MODULE[0]))
#define NLED (NMOD * MOD_LEDS)
#define NKETTE (NMOD / NSEG)
#define NREIHE (NSEG * MOD_H)      /* LED-Reihen einer Kette */
#define REIHE (1.0f / NREIHE)      /* Reihenabstand im Verhaeltnis zur Flamme */

enum { P_FLAMME, P_ALLES, P_EINZELN, P_ZEILEN, P_SPALTEN, P_ANZAHL };
static const char *const NAME[] = {"Flamme", "Alle LEDs an (Waermetest)", "Einzelne LED", "Zeilen", "Spalten"};
static const uint8_t STUFEN[] = {64, 128, 192, 255};

static flame_t s_flamme;
static float s_x[NLED], s_y[NLED], s_d[NLED], s_soll[NLED], s_zeige[NLED], s_rest[NLED];
static float s_bild[3][NLED]; /* voriges, naechstes und das gerade gerechnete Flammenbild */
static uint8_t s_pwm[NMOD][IS31_PWM_BYTES];

static void punkte_anlegen(void)
{
    for (int m = 0, i = 0; m < NMOD; m++)
        for (int y = 0; y < MOD_H; y++)
            for (int x = 0; x < MOD_W; x++, i++) {
                float mx, my;
                layout_pos_mm(TIEFE ? MODULE[m].kette : CONFIG_FLAMME_VARIANTE, x, y, &mx, &my);
                s_x[i] = (mx - 45.0f) / 45.0f;
                if (SPIEGELN && MODULE[m].kette == 1) s_x[i] = -s_x[i];
                s_y[i] = 1.0f - ((NSEG - 1 - MODULE[m].segment) * 256.0f + my) / (NSEG * 256.0f);
                s_d[i] = TIEFE ? MODULE[m].kette - 1.0f : 0.0f; /* 0 = hellste Ebene */
            }
}

/* Entzuenden: jede Spalte jeder Kette auf die Hoehe h stauchen, s_soll -> s_zeige */
static void stauchen(float h)
{
    float ein[NREIHE], aus[NREIHE];
    for (int k = 0; k < NKETTE; k++)
        for (int x = 0; x < MOD_W; x++) {
#define LED(r) ((k * NSEG + (r) / MOD_H) * MOD_LEDS + (MOD_H - 1 - (r) % MOD_H) * MOD_W + x)
            for (int r = 0; r < NREIHE; r++) ein[r] = s_soll[LED(r)];
            zuenden_spalte(ein, aus, NREIHE, h);
            for (int r = 0; r < NREIHE; r++) s_zeige[LED(r)] = aus[r];
#undef LED
        }
}

/* T_DRUCK: Taster ist sicher gedrueckt (nach 25 ms). T_KURZ: vor 0,6 s wieder losgelassen.
 * T_LANG: 0,6 s gehalten, danach alle 0,7 s noch einmal. */
enum { T_NICHTS, T_DRUCK, T_KURZ, T_LANG };
#define ENTPRELLEN_US 25000
#define LANG_US 600000
#define WIEDERHOLEN_US 700000
/* still: Dieser Druck loest nichts mehr aus. Am Start gesetzt: Wer beim Einschalten schon drueckt, loest nichts aus. */
typedef struct { int pin; int64_t seit, lang; bool still, druck, gehalten; } taster_t;
static taster_t s_boot = {CONFIG_FLAMME_PIN_TASTER, 1, 0, true, false, false},
                s_aussen = {CONFIG_FLAMME_PIN_TASTER_AUSSEN, 1, 0, true, false, false};

static int taster(taster_t *t)
{
    int64_t jetzt = esp_timer_get_time();
    if (gpio_get_level(t->pin) == 0) {
        if (!t->seit) { t->seit = jetzt; t->lang = jetzt + LANG_US; t->still = t->druck = t->gehalten = false; }
        if (t->still) return T_NICHTS;
        if (!t->druck) {
            if (jetzt - t->seit <= ENTPRELLEN_US) return T_NICHTS;
            t->druck = true;
            return T_DRUCK;
        }
        if (jetzt >= t->lang) { t->lang = jetzt + WIEDERHOLEN_US; t->gehalten = true; return T_LANG; }
        return T_NICHTS;
    }
    int r = t->seit && !t->still && t->druck && !t->gehalten ? T_KURZ : T_NICHTS;
    t->seit = 0;
    return r;
}

static void module_starten(int stufe)
{
    for (int m = 0; m < NMOD; m++) ESP_ERROR_CHECK(is31_chip_init(MODULE[m].cs, STUFEN[stufe]));
}

/* Leuchtring des Tasters: an, solange die Lampe am Strom haengt, aber aus ist */
static void bereit_anzeigen(bool an)
{
    if (CONFIG_FLAMME_PIN_TASTER_LED >= 0) gpio_set_level(CONFIG_FLAMME_PIN_TASTER_LED, an);
}

static int stufe_lesen(void)
{
    uint8_t v = 1; /* ohne gespeicherten Wert: 50 % */
    nvs_handle_t h;
    if (nvs_open("flamme", NVS_READONLY, &h) == ESP_OK) {
        nvs_get_u8(h, "stufe", &v);
        nvs_close(h);
    }
    return v < sizeof STUFEN ? v : 1;
}

static void stufe_merken(int stufe)
{
    nvs_handle_t h;
    if (nvs_open("flamme", NVS_READWRITE, &h) != ESP_OK) return;
    nvs_set_u8(h, "stufe", (uint8_t)stufe);
    nvs_commit(h);
    nvs_close(h);
}

static void muster(int prog, int schritt)
{
    for (int i = 0; i < NLED; i++) {
        int x = i % MOD_W, y = i / MOD_W % MOD_H;
        bool an = prog == P_ALLES || (prog == P_EINZELN && i == schritt % NLED) ||
                  (prog == P_ZEILEN && y == schritt % MOD_H) || (prog == P_SPALTEN && x == schritt % MOD_W);
        s_soll[i] = an ? 255.0f : 0.0f;
    }
}

void app_main(void)
{
    gpio_config_t g = {.pin_bit_mask = 1ULL << CONFIG_FLAMME_PIN_TASTER | 1ULL << CONFIG_FLAMME_PIN_TASTER_AUSSEN,
                       .mode = GPIO_MODE_INPUT, .pull_up_en = GPIO_PULLUP_ENABLE};
    ESP_ERROR_CHECK(gpio_config(&g));
    if (CONFIG_FLAMME_PIN_TASTER_LED >= 0) {
        gpio_reset_pin(CONFIG_FLAMME_PIN_TASTER_LED);
        gpio_set_level(CONFIG_FLAMME_PIN_TASTER_LED, 0);
        gpio_set_direction(CONFIG_FLAMME_PIN_TASTER_LED, GPIO_MODE_OUTPUT);
    }
    esp_err_t e = nvs_flash_init();
    if (e == ESP_ERR_NVS_NO_FREE_PAGES || e == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        nvs_flash_erase();
        nvs_flash_init();
    }
    int stufe = stufe_lesen(), prog = P_FLAMME, schritt = 0;
    bool aus = false;
    ESP_ERROR_CHECK(is31_bus_init(CONFIG_FLAMME_PIN_SCK, CONFIG_FLAMME_PIN_MOSI, CONFIG_FLAMME_PIN_SDB, CONFIG_FLAMME_SPI_KHZ));
    /* Erst alle CS auf HIGH, damit kein Treiber fremde Daten mitliest */
    for (int m = 0; m < NMOD; m++) {
        gpio_reset_pin(MODULE[m].cs);
        gpio_set_level(MODULE[m].cs, 1);
        gpio_set_direction(MODULE[m].cs, GPIO_MODE_OUTPUT);
    }
    module_starten(stufe);
    punkte_anlegen();
    if (!flame_init(&s_flamme, NLED, s_x, s_y, s_d, REIHE, esp_random())) {
        ESP_LOGE(TAG, "Zu wenig Speicher fuer die Flamme");
        is31_shutdown();
        return;
    }
    ESP_LOGI(TAG, "Firmware " VERSION ", Aufbau: " AUFBAU ", %d Modul(e), %d LEDs, Helligkeit %d %%", NMOD, NLED, STUFEN[stufe] * 100 / 255);

    float *vorher = s_bild[0], *nachher = s_bild[1], *neu = s_bild[2];
    const int64_t takt = 1000000 / FPS_AUS;
    int64_t naechster = esp_timer_get_time(), rechen_max = 0, melden = naechster;
    int64_t zuenden_ab = naechster; /* nach dem Einschalten entzuendet sich die Flamme */
    for (uint32_t bild = 0;; bild++) {
        int64_t t0 = esp_timer_get_time();
        int boot = taster(&s_boot), aussen = taster(&s_aussen);
        if (aus) { /* Treiber liegen ueber SDB still, ein Druck schaltet sofort wieder ein */
            if (boot == T_DRUCK || aussen == T_DRUCK) {
                /* Dieser Druck ist damit verbraucht: Halten oder Loslassen loest nichts mehr aus */
                if (boot == T_DRUCK) s_boot.still = true;
                if (aussen == T_DRUCK) s_aussen.still = true;
                aus = false;
                module_starten(stufe);
                bereit_anzeigen(false);
                memset(s_rest, 0, sizeof s_rest);
                zuenden_ab = esp_timer_get_time();
                ESP_LOGI(TAG, "Ein");
            } else {
                vTaskDelay(pdMS_TO_TICKS(5));
            }
            naechster = esp_timer_get_time();
            bild--; /* angefangenes Flammenbild danach zu Ende rechnen */
            continue;
        }
        if (aussen == T_KURZ) {
            aus = true;
            is31_shutdown();
            bereit_anzeigen(true);
            ESP_LOGI(TAG, "Aus");
            bild--;
            continue;
        }
        if (boot == T_KURZ) {
            prog = (prog + 1) % P_ANZAHL;
            schritt = 0;
            memset(s_rest, 0, sizeof s_rest);
            ESP_LOGI(TAG, "Programm: %s", NAME[prog]);
        } else if (boot == T_LANG || aussen == T_LANG) {
            stufe = (stufe + 1) % (int)sizeof STUFEN;
            for (int m = 0; m < NMOD; m++) ESP_ERROR_CHECK_WITHOUT_ABORT(is31_set_gcc(MODULE[m].cs, STUFEN[stufe]));
            stufe_merken(stufe);
            ESP_LOGI(TAG, "Helligkeit: %d %%", STUFEN[stufe] * 100 / 255);
        }
        const float *zeige = s_soll;
        if (prog == P_FLAMME) {
            /* Rechenlast auf TEILER Durchlaeufe verteilen */
            int k = bild % TEILER, von = NLED * k / TEILER, bis = NLED * (k + 1) / TEILER;
            if (k == 0) {
                float *t = vorher;
                vorher = nachher;
                nachher = neu;
                neu = t;
                flame_step();
            }
            for (int m = von / MOD_LEDS; m * MOD_LEDS < bis; m++) { /* jede Kette mit ihrem Zeitversatz */
                int a = m * MOD_LEDS > von ? m * MOD_LEDS : von, b = (m + 1) * MOD_LEDS < bis ? (m + 1) * MOD_LEDS : bis;
                flame_render_alt(&s_flamme, neu, a, b, MODULE[m].kette * VERSATZ);
            }
            for (int i = von; i < bis; i++) {
                float v = neu[i] * VERSTAERKUNG;
                neu[i] = 255.0f * powf(v > 1.0f ? 1.0f : v, GAMMA);
            }
            float w = (k + 1.0f) / TEILER;
            for (int i = 0; i < NLED; i++) s_soll[i] = vorher[i] + w * (nachher[i] - vorher[i]);
            float seit = (t0 - zuenden_ab) / 1e6f;
            if (seit < ZUENDEN_DAUER) {
                stauchen(zuenden_hoehe(seit));
                zeige = s_zeige;
            }
        } else if (bild % (FPS_AUS / 4) == 0) { /* vier Schritte pro Sekunde */
            muster(prog, schritt);
            if (prog == P_EINZELN) {
                int i = schritt % NLED;
                ESP_LOGI(TAG, "Modul %d, D%d (Spalte %d, Reihe %d)", i / MOD_LEDS + 1, i % MOD_LEDS + 1, i % MOD_W + 1, i / MOD_W % MOD_H + 1);
            }
            schritt++;
        }
        /* Rundungsrest ins naechste Bild mitnehmen: weiche Uebergaenge im Dunkeln */
        for (int i = 0; i < NLED; i++) {
            float v = zeige[i] + s_rest[i];
            int p = (int)v;
            if (p > 255) p = 255;
            s_rest[i] = v - p > 1.0f ? 0.0f : v - p;
            int j = i % MOD_LEDS;
            s_pwm[i / MOD_LEDS][layout_index(j % MOD_W, j / MOD_W)] = (uint8_t)p;
        }
        for (int m = 0; m < NMOD; m++) ESP_ERROR_CHECK_WITHOUT_ABORT(is31_write_pwm(MODULE[m].cs, s_pwm[m]));

        int64_t t1 = esp_timer_get_time();
        if (t1 - t0 > rechen_max) rechen_max = t1 - t0;
        if (t1 - melden > 10000000) {
            ESP_LOGI(TAG, "%s, laengstes Bild %lld us von %lld us", NAME[prog], rechen_max, takt);
            rechen_max = 0;
            melden = t1;
        }
        naechster += takt;
        int64_t rest = naechster - esp_timer_get_time();
        if (rest < -100000) naechster = esp_timer_get_time(); /* nach Stau neu anfangen */
        vTaskDelay(rest > 1000 ? pdMS_TO_TICKS(rest / 1000) : 1);
    }
}
