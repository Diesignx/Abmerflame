#include "is31fl3743b.h"
#include <string.h>
#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_check.h"
#include "esp_rom_sys.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

/* Befehlsbyte: Bit 7 = 0 schreiben, Bits 6..4 = Kennung 101, Bits 3..0 = Seite */
#define PAGE_PWM   0x50
#define PAGE_SCALE 0x51
#define PAGE_FUNC  0x52
#define REG_CONFIG 0x00
#define REG_GCC    0x01
#define REG_PULL   0x02
#define REG_RESET  0x2F
#define CONFIG_ON  0x39 /* SWS = 0011 (8 Zeilen), Bit 3 = 1, SSD = 1 (an) */

static const char *TAG = "is31";
static spi_device_handle_t s_dev;
static int s_sdb = -1;
static WORD_ALIGNED_ATTR uint8_t s_buf[2 + IS31_PWM_BYTES];

static esp_err_t send(int cs, uint8_t page, uint8_t reg, const uint8_t *data, int n)
{
    s_buf[0] = page;
    s_buf[1] = reg;
    memcpy(s_buf + 2, data, n);
    spi_transaction_t t = {.length = 8 * (2 + n), .tx_buffer = s_buf};
    gpio_set_level(cs, 0);
    esp_rom_delay_us(1);
    esp_err_t e = spi_device_polling_transmit(s_dev, &t);
    esp_rom_delay_us(1);
    gpio_set_level(cs, 1);
    return e;
}

static esp_err_t send1(int cs, uint8_t reg, uint8_t v) { return send(cs, PAGE_FUNC, reg, &v, 1); }

esp_err_t is31_bus_init(int sck, int mosi, int sdb, int khz)
{
    s_sdb = sdb;
    gpio_reset_pin(sdb);
    gpio_set_level(sdb, 0);
    ESP_RETURN_ON_ERROR(gpio_set_direction(sdb, GPIO_MODE_OUTPUT), TAG, "SDB");
    spi_bus_config_t b = {.sclk_io_num = sck, .mosi_io_num = mosi, .miso_io_num = -1,
                          .quadwp_io_num = -1, .quadhd_io_num = -1, .max_transfer_sz = sizeof s_buf};
    ESP_RETURN_ON_ERROR(spi_bus_initialize(SPI2_HOST, &b, SPI_DMA_CH_AUTO), TAG, "SPI-Bus");
    spi_device_interface_config_t d = {.clock_speed_hz = khz * 1000, .mode = 0, .spics_io_num = -1, .queue_size = 1};
    ESP_RETURN_ON_ERROR(spi_bus_add_device(SPI2_HOST, &d, &s_dev), TAG, "SPI-Geraet");
    return ESP_OK;
}

esp_err_t is31_chip_init(int cs, uint8_t gcc)
{
    uint8_t block[IS31_PWM_BYTES];
    gpio_reset_pin(cs);
    gpio_set_level(cs, 1);
    ESP_RETURN_ON_ERROR(gpio_set_direction(cs, GPIO_MODE_OUTPUT), TAG, "CS");
    gpio_set_level(s_sdb, 1);
    vTaskDelay(pdMS_TO_TICKS(2));
    ESP_RETURN_ON_ERROR(send1(cs, REG_RESET, 0xAE), TAG, "Reset");
    vTaskDelay(pdMS_TO_TICKS(3));
    memset(block, 0, sizeof block);
    ESP_RETURN_ON_ERROR(send(cs, PAGE_PWM, 1, block, sizeof block), TAG, "PWM");
    memset(block, 0xFF, sizeof block);
    ESP_RETURN_ON_ERROR(send(cs, PAGE_SCALE, 1, block, sizeof block), TAG, "Skalierung");
    ESP_RETURN_ON_ERROR(send1(cs, REG_PULL, 0x33), TAG, "Pull");
    ESP_RETURN_ON_ERROR(send1(cs, REG_GCC, gcc), TAG, "GCC");
    return send1(cs, REG_CONFIG, CONFIG_ON);
}

esp_err_t is31_write_pwm(int cs, const uint8_t pwm[IS31_PWM_BYTES]) { return send(cs, PAGE_PWM, 1, pwm, IS31_PWM_BYTES); }
esp_err_t is31_set_gcc(int cs, uint8_t gcc) { return send1(cs, REG_GCC, gcc); }
void is31_shutdown(void) { if (s_sdb >= 0) gpio_set_level(s_sdb, 0); }
