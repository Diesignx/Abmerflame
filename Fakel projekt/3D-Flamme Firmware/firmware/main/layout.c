#include "layout.h"
#include <math.h>

/* Quersteg (von oben) -> SW-Ausgang; je Steg eine Reihe darueber und darunter */
static const uint8_t SW_VON_STEG[8] = {8, 6, 4, 2, 1, 3, 5, 7};
/* Spalte -> CS fuer gerade und ungerade Reihen */
static const uint8_t CS_VON_SPALTE[MOD_W][2] = {
    {9, 8}, {7, 6}, {5, 4}, {3, 2}, {18, 17}, {15, 14}, {13, 12}, {11, 10}, {1, 16}};

int layout_index(int x, int y)
{
    return (SW_VON_STEG[y / 2] - 1) * 18 + CS_VON_SPALTE[x][y % 2] - 1;
}

void layout_pos_mm(int variante, int x, int y, float *mm_x, float *mm_y)
{
    float py = 8.0f + 16.0f * y;
    float u = fmodf(py / 256.0f + variante / 3.0f, 1.0f);
    *mm_x = 5.0f + 10.0f * x + 5.0f * (4.0f * fabsf(u - 0.5f) - 1.0f);
    *mm_y = py;
}
