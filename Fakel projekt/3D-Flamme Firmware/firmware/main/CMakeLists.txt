idf_component_register(SRCS "main.c" "flame.c" "zuenden.c" "layout.c" "is31fl3743b.c"
                       INCLUDE_DIRS "."
                       REQUIRES driver esp_timer nvs_flash)
