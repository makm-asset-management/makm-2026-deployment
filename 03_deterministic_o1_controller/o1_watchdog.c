#include "o1_watchdog.h"

#include <stdio.h>

static const int16_t sine_lut[PHASE_LUT_40_LEN] = {
    0,     1564,  3090,  4540,  5878,  7071,  8090,  8910,  9511,  9877,
    10000, 9877,  9511,  8910,  8090,  7071,  5878,  4540,  3090,  1564,
    0,     -1564, -3090, -4540, -5878, -7071, -8090, -8910, -9511, -9877,
    -10000, -9877, -9511, -8910, -8090, -7071, -5878, -4540, -3090, -1564
};

o1_output_t o1_evaluate_step(uint16_t requested_duty_permille,
                             uint8_t phase_step)
{
    o1_output_t output;
    uint8_t sine_index = (uint8_t)(phase_step % PHASE_LUT_40_LEN);
    uint8_t cosine_index =
        (uint8_t)((phase_step + 10U) % PHASE_LUT_40_LEN);

    output.duty_permille = requested_duty_permille;
    output.status = O1_STATUS_NOMINAL;

    if (requested_duty_permille > MAX_DUTY_PERMILLE) {
        output.duty_permille = MAX_DUTY_PERMILLE;
        output.status = O1_STATUS_CLAMPED;
    } else if (requested_duty_permille == 0U) {
        output.status = O1_STATUS_IDLE;
    }

    output.sin_x10000 = sine_lut[sine_index];
    output.cos_x10000 = sine_lut[cosine_index];
    return output;
}

#ifndef O1_WATCHDOG_NO_MAIN
int main(void)
{
    uint16_t requested;

    puts("=== Module 03: Deterministic O(1) Controller Self-Test ===");
    for (requested = 0U; requested <= 1000U; requested += 100U) {
        o1_output_t output = o1_evaluate_step(requested, (uint8_t)requested);
        printf("Request: %4u -> Duty: %3u | sin: %6d | cos: %6d | status: %u\n",
               (unsigned)requested,
               (unsigned)output.duty_permille,
               (int)output.sin_x10000,
               (int)output.cos_x10000,
               (unsigned)output.status);
    }
    return 0;
}
#endif
