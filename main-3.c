/*
 * flame_master: berechnet eine realistische, lückenlose Flamme auf einer
 * 9x48-Matrix (3 Module à 9x16) mit einem eigenen neuronalen Netz und
 * sendet die drei Ausschnitte per SPI an die Slave-Module.
 *
 * Das neuronale Netz (flame_net.c) erzeugt die organische Flammenstruktur.
 * Ein latenter Zustand wird pro Frame mit Rauschen + Trägheit aktualisiert,
 * sodass die Flamme nie wiederholt wird.
 *
 * SPI-Pins (Master):
 *   MOSI = IO11, SCK = IO12
 *   CS1  = IO10 (Modul 1, oben), CS2 = IO9 (Modul 2, Mitte), CS3 = IO8 (Modul 3, unten)
 */
#include <math.h>
#include <string.h>

#include "driver/spi_master.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "flame_net.h"

static const char *TAG = "flame_master";

/* Matrix-Dimensionen */
#define CANDLE_W 9
#define CANDLE_H 48          /* 3 Module x 16 Zeilen */
#define MODULE_H 16          /* Zeilen pro Modul */
#define NUM_MODULES 3

/* SPI-Konfiguration */
#define SPI_HOST SPI2_HOST
#define PIN_MOSI 11
#define PIN_SCK  12
#define PIN_CS1  10
#define PIN_CS2  9
#define PIN_CS3  8
#define SPI_CLK_HZ 10000000  /* 10 MHz */

/* Frame-Rate */
#define FPS 30

static spi_device_handle_t s_spi_dev[NUM_MODULES];
static uint8_t s_frame[CANDLE_H][CANDLE_W];
static flame_net_state_t s_net;

/* ------------------------------------------------------------------ */
/* Flammen-Rendering mit dem neuronalen Netz                           */
/* ------------------------------------------------------------------ */

static void render_flame(float t)
{
    for (int y = 0; y < CANDLE_H; y++) {
        for (int x = 0; x < CANDLE_W; x++) {
            float v = flame_net_pixel(&s_net, x, y, t);
            s_frame[y][x] = (uint8_t)(v * 255.0f);
        }
    }
}

/* ------------------------------------------------------------------ */
/* SPI-Sendung                                                         */
/* ------------------------------------------------------------------ */

static esp_err_t send_module(int module, int start_row)
{
    uint8_t buf[MODULE_H * CANDLE_W];
    for (int y = 0; y < MODULE_H; y++) {
        memcpy(&buf[y * CANDLE_W], s_frame[start_row + y], CANDLE_W);
    }

    spi_transaction_t t = {
        .length = sizeof(buf) * 8,
        .tx_buffer = buf,
    };
    return spi_device_transmit(s_spi_dev[module], &t);
}

/* ------------------------------------------------------------------ */
/* Init                                                                */
/* ------------------------------------------------------------------ */

static void spi_init(void)
{
    spi_bus_config_t bus_cfg = {
        .mosi_io_num = PIN_MOSI,
        .miso_io_num = -1,
        .sclk_io_num = PIN_SCK,
        .quadwp_io_num = -1,
        .quadhd_io_num = -1,
        .max_transfer_sz = MODULE_H * CANDLE_W,
    };
    ESP_ERROR_CHECK(spi_bus_initialize(SPI_HOST, &bus_cfg, SPI_DMA_CH_AUTO));

    const int cs_pins[NUM_MODULES] = {PIN_CS1, PIN_CS2, PIN_CS3};
    for (int i = 0; i < NUM_MODULES; i++) {
        spi_device_interface_config_t dev_cfg = {
            .mode = 0,
            .clock_speed_hz = SPI_CLK_HZ,
            .spics_io_num = cs_pins[i],
            .queue_size = 1,
        };
        ESP_ERROR_CHECK(spi_bus_add_device(SPI_HOST, &dev_cfg, &s_spi_dev[i]));
    }
    ESP_LOGI(TAG, "SPI Master bereit (MOSI=%d, SCK=%d, CS1=%d, CS2=%d, CS3=%d)",
             PIN_MOSI, PIN_SCK, PIN_CS1, PIN_CS2, PIN_CS3);
}

void app_main(void)
{
    ESP_LOGI(TAG, "Flame Master startet (neuronales Netz)");
    spi_init();
    flame_net_init(&s_net);

    float t = 0.0f;
    int64_t last = esp_timer_get_time();

    while (true) {
        /* Frame-Timing: 30 fps */
        int64_t now = esp_timer_get_time();
        float dt = (now - last) / 1e6f;
        last = now;
        t += dt;

        /* Latenten Zustand des Netzes aktualisieren (nie wiederholend). */
        flame_net_update(&s_net, dt);

        /* Flamme mit dem Netz rendern und an die 3 Module senden. */
        render_flame(t);
        ESP_ERROR_CHECK(send_module(0, 0));    /* Zeile 0-15  -> Modul 1 (oben) */
        ESP_ERROR_CHECK(send_module(1, 16));   /* Zeile 16-31 -> Modul 2 (Mitte) */
        ESP_ERROR_CHECK(send_module(2, 32));   /* Zeile 32-47 -> Modul 3 (unten) */

        /* Auf die nächste Frame-Grenze warten. */
        int64_t frame_us = 1000000 / FPS;
        int64_t elapsed = esp_timer_get_time() - now;
        if (elapsed < frame_us) {
            vTaskDelay(pdMS_TO_TICKS((frame_us - elapsed) / 1000));
        }
    }
}
