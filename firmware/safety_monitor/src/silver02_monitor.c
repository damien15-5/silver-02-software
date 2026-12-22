#include "silver02_monitor.h"
#include <math.h>

void s02_mon_init(s02_mon_ctx_t *ctx) {
    ctx->veto_latched = false;
    ctx->last_reasons = 0U;
}

bool s02_mon_clear_latch(s02_mon_ctx_t *ctx, bool standstill, bool operator_reset) {
    if (standstill && operator_reset) {
        ctx->veto_latched = false;
        ctx->last_reasons = 0U;
        return true;
    }
    return false;
}

s02_mon_verdict_t s02_mon_eval(s02_mon_ctx_t *ctx, const s02_mon_input_t *in) {
    s02_mon_verdict_t v = {false, false, 0.0f, 0U};
    uint16_t bits = 0U;

    if (ctx->veto_latched) bits |= S02_VETO_LATCHED;
    if (in->now_ms < in->planner_hb_ms || (in->now_ms - in->planner_hb_ms) > S02_MON_HB_TIMEOUT_MS) bits |= S02_VETO_HB_LOST;
    if (in->now_ms < in->plan_ts_ms || (in->now_ms - in->plan_ts_ms) > S02_MON_PLAN_TIMEOUT_MS) bits |= S02_VETO_PLAN_EXPIRED;
    if (!in->inside_geofence) bits |= S02_VETO_GEOFENCE;
    if (!in->doors_latched) bits |= S02_VETO_DOOR;
    if (!in->sensors_healthy) bits |= S02_VETO_SENSORS;
    if (!in->indep_obstacle_clear) bits |= S02_VETO_OBSTACLE;
    if (in->loc_uncertainty_m > S02_MON_MAX_LOC_UNCERT_M) bits |= S02_VETO_LOC_DRIFT;
    if (fabsf(in->req_steer_rad) > S02_MON_MAX_STEER_RAD) bits |= S02_VETO_STEER_LIMIT;
    if (in->req_accel_ms2 > 2.5f) bits |= S02_VETO_ACCEL_LIMIT;

    float k = fabsf(in->req_curvature_1_m);
    float v_curv_kmh = (k < 1e-5f) ? S02_MON_TRIAL_MAX_KMH : (sqrtf(S02_MON_MAX_LAT_MS2 / k) * 3.6f);

    float avail = in->free_corridor_m - S02_MON_BUFFER_M;
    float v_corr_kmh = 0.0f;
    if (avail > 0.0f) {
        float v_ms = S02_MON_DECEL_MS2 * (-S02_MON_DELAY_S + sqrtf(S02_MON_DELAY_S * S02_MON_DELAY_S + 2.0f * avail / S02_MON_DECEL_MS2));
        v_corr_kmh = v_ms * 3.6f;
    }

    float perm = S02_MON_TRIAL_MAX_KMH;
    if (v_curv_kmh < perm) perm = v_curv_kmh;
    if (v_corr_kmh < perm) perm = v_corr_kmh;

    float v_now_ms = fabsf(in->speed_kmh) / 3.6f;
    float stop_env = v_now_ms * S02_MON_DELAY_S + (v_now_ms * v_now_ms) / (2.0f * S02_MON_DECEL_MS2) + S02_MON_BUFFER_M;
    if (stop_env > in->free_corridor_m) bits |= S02_VETO_STOP_ENVELOPE;
    if (in->req_speed_kmh > perm + 0.5f) bits |= S02_VETO_SPEED_LIMIT;

    v.reason_bits = bits;
    v.veto = (bits != 0U);
    v.safe_stop_req = v.veto;
    v.permitted_speed_kmh = v.veto ? 0.0f : perm;

    if (v.veto) {
        ctx->veto_latched = true;
        ctx->last_reasons = bits;
    }
    return v;
}
