#ifndef O1_WATCHDOG_H
#define O1_WATCHDOG_H

#include <stdint.h>

#define PHASE_LUT_40_LEN 40U
#define RING_LUT_19_LEN 19U
#define MAX_DUTY_PERMILLE 900U

typedef enum {
    O1_STATUS_IDLE = 0,
    O1_STATUS_NOMINAL = 1,
    O1_STATUS_CLAMPED = 2
} o1_status_t;

typedef struct {
    uint16_t duty_permille;
    int16_t sin_x10000;
    int16_t cos_x10000;
    o1_status_t status;
} o1_output_t;

o1_output_t o1_evaluate_step(uint16_t requested_duty_permille,
                             uint8_t phase_step);

#endif
