/* Treiber fuer den LED-Matrixtreiber IS31FL3743B (SPI, nur Schreiben). */
#pragma once
#include <stdint.h>
#include "esp_err.h"
#define IS31_PWM_BYTES 144 /* 8 Zeilen x 18 Spalten */

esp_err_t is31_bus_init(int sck, int mosi, int sdb, int khz);
esp_err_t is31_chip_init(int cs, uint8_t gcc);
esp_err_t is31_write_pwm(int cs, const uint8_t pwm[IS31_PWM_BYTES]);
/* Gesamtstrom 0..255 */
esp_err_t is31_set_gcc(int cs, uint8_t gcc);
void is31_shutdown(void);
