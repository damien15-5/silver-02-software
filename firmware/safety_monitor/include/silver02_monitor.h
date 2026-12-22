#ifndef SILVER02_SAFETY_MONITOR_H
#define SILVER02_SAFETY_MONITOR_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Separate non-AI MCU Safety Monitor (D13, D14, E12, E14) */
#define S02_MON_HB_TIMEOUT_MS     60U
#define S02_MON_PLAN_TIMEOUT_MS   100U
#define S02_MON_TRIAL_MAX_KMH     10.0f
#define S02_MON_MAX_LAT_MS2       1.5f
#define S02_MON_DELAY_S           0.25f
#define S02_MON_DECEL_MS2         1.5f
#define S02_MON_BUFFER_M          2.0f
#define S02_MON_MAX_STEER_RAD     0.628f
#define S02_MON_MAX_LOC_UNCERT_M  0.35f

typedef struct {
    uint32_t now_ms;
    uint32_t planner_hb_ms;
    uint32_t plan_ts_ms;
    float speed_kmh;
    float req_speed_kmh;
    float req_accel_ms2;
    float req_steer_rad;
    float req_curvature_1_m;
    float free_corridor_m;
    bool inside_geofence;
    bool doors_latched;
    float loc_uncertainty_m;
    bool sensors_healthy;
    bool indep_obstacle_clear;
} s02_mon_input_t;

typedef struct {
    bool veto;
    bool safe_stop_req;
    float permitted_speed_kmh;
    uint16_t reason_bits;
} s02_mon_verdict_t;

typedef struct {
    bool veto_latched;
    uint16_t last_reasons;
} s02_mon_ctx_t;

#define S02_VETO_LATCHED        (1U << 0)
#define S02_VETO_HB_LOST        (1U << 1)
#define S02_VETO_PLAN_EXPIRED   (1U << 2)
#define S02_VETO_GEOFENCE       (1U << 3)
#define S02_VETO_DOOR           (1U << 4)
#define S02_VETO_SENSORS        (1U << 5)
#define S02_VETO_OBSTACLE       (1U << 6)
#define S02_VETO_LOC_DRIFT      (1U << 7)
#define S02_VETO_STEER_LIMIT    (1U << 8)
#define S02_VETO_STOP_ENVELOPE  (1U << 9)
#define S02_VETO_SPEED_LIMIT    (1U << 10)
#define S02_VETO_ACCEL_LIMIT    (1U << 11)

void s02_mon_init(s02_mon_ctx_t *ctx);
bool s02_mon_clear_latch(s02_mon_ctx_t *ctx, bool standstill, bool operator_reset);
s02_mon_verdict_t s02_mon_eval(s02_mon_ctx_t *ctx, const s02_mon_input_t *in);

#ifdef __cplusplus
}
#endif

#endif
