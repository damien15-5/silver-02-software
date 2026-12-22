#include "silver02_vcu.h"
#include <math.h>

static float clampf(float x, float lo, float hi) {
    if (x < lo) return lo;
    if (x > hi) return hi;
    return x;
}

static bool age_ok(uint32_t now_ms, uint32_t ts_ms, uint32_t max_age_ms) {
    if (now_ms < ts_ms) return false;
    return (now_ms - ts_ms) <= max_age_ms;
}

void s02_vcu_init(s02_vcu_ctx_t *ctx) {
    ctx->state = S02_STATE_OFF;
    ctx->active_gear = S02_GEAR_N;
    ctx->restart_latched = false;
    ctx->conflict_latched = false;
    ctx->last_torque_nm = 0.0f;
    ctx->fault_flags = 0U;
}

s02_vcu_outputs_t s02_vcu_step(s02_vcu_ctx_t *ctx, const s02_vcu_inputs_t *in, float dt_s) {
    s02_vcu_outputs_t out = {S02_STATE_OFF, S02_GEAR_N, false, false, 0.0f, 0U};
    uint16_t flt = 0U;

    /* 1. Validate E12 signal ages */
    bool input_fresh = age_ok(in->now_ms, in->input_ts_ms, S02_MAX_INPUT_AGE_MS);
    bool bms_fresh = age_ok(in->now_ms, in->bms_ts_ms, S02_MAX_BMS_AGE_MS);
    bool mon_fresh = age_ok(in->now_ms, in->monitor_ts_ms, S02_MAX_MONITOR_AGE_MS);

    if (!input_fresh || !in->input_supply_ok) flt |= S02_FLT_INPUT_STALE;
    if (!bms_fresh) flt |= S02_FLT_BMS_STALE;
    if (!mon_fresh) flt |= S02_FLT_MONITOR_STALE;

    /* 2. Dual-channel thumb rocker plausibility & brake priority */
    bool rocker_range_ok = (in->rocker_a >= -1.05f && in->rocker_a <= 1.05f &&
                            in->rocker_b >= -1.05f && in->rocker_b <= 1.05f &&
                            in->brake_paddle >= 0.0f && in->brake_paddle <= 1.05f);
    bool rocker_match_ok = fabsf(in->rocker_a - in->rocker_b) <= S02_MISMATCH_TOL;
    bool rocker_valid = input_fresh && in->input_supply_ok && rocker_range_ok && rocker_match_ok;
    if (!rocker_match_ok || !rocker_range_ok) flt |= S02_FLT_INPUT_MISMATCH;

    float rocker_avg = clampf(0.5f * (in->rocker_a + in->rocker_b), -1.0f, 1.0f);
    bool rocker_neutral = fabsf(rocker_avg) <= S02_DEADBAND;
    bool brake_active = in->brake_switch || (in->brake_paddle > 0.05f);

    if (brake_active && rocker_avg > S02_DEADBAND) {
        ctx->conflict_latched = true;
        flt |= S02_FLT_BRAKE_OVERRIDE;
    } else if (ctx->conflict_latched && rocker_neutral && !brake_active) {
        ctx->conflict_latched = false;
    }

    float drive_demand = 0.0f;
    if (rocker_valid && !brake_active && !ctx->conflict_latched && rocker_avg > S02_DEADBAND) {
        drive_demand = clampf((rocker_avg - S02_DEADBAND) / (1.0f - S02_DEADBAND), 0.0f, 1.0f);
    }

    /* 3. Hard overrides: E-stop, safety monitor veto, charge plug */
    if (in->estop_pressed || in->monitor_veto) {
        flt |= in->estop_pressed ? S02_FLT_ESTOP : S02_FLT_MONITOR_VETO;
        ctx->state = S02_STATE_STOP;
        ctx->active_gear = S02_GEAR_N;
        ctx->restart_latched = true;
        ctx->last_torque_nm = 0.0f;
        ctx->fault_flags = flt;
        out.state = ctx->state;
        out.fault_flags = flt;
        return out;
    }

    if (in->charge_plug) {
        ctx->last_torque_nm = 0.0f;
        ctx->active_gear = S02_GEAR_N;
        if (fabsf(in->speed_kmh) < 0.5f) {
            ctx->state = S02_STATE_CHARGE;
        } else {
            ctx->state = S02_STATE_STOP;
            ctx->restart_latched = true;
            flt |= S02_FLT_PLUG_CONFLICT;
        }
        ctx->fault_flags = flt;
        out.state = ctx->state;
        out.fault_flags = flt;
        return out;
    }

    if (!in->key_on) {
        s02_vcu_init(ctx);
        out.state = S02_STATE_OFF;
        return out;
    }

    /* 4. Preconditions */
    bool subsys_ok = in->bms_ready && bms_fresh && in->inverter_ready && in->isolation_ok;
    if (!subsys_ok) flt |= S02_FLT_SUBSYS_NOT_READY;
    if (!in->doors_latched) flt |= S02_FLT_DOOR_OPEN;

    /* 5. E10 state transitions */
    switch (ctx->state) {
        case S02_STATE_OFF:
        case S02_STATE_CHARGE:
            ctx->state = S02_STATE_CHECK;
            ctx->active_gear = S02_GEAR_N;
            break;

        case S02_STATE_STOP:
            if (fabsf(in->speed_kmh) < 0.2f && rocker_neutral && in->gear_req == S02_GEAR_N &&
                brake_active && rocker_valid && in->doors_latched && subsys_ok && mon_fresh &&
                in->auth_enable) {
                ctx->restart_latched = false;
                ctx->state = S02_STATE_CHECK;
            }
            break;

        case S02_STATE_CHECK:
            if (brake_active && rocker_neutral && rocker_valid && in->gear_req == S02_GEAR_N &&
                in->auth_enable && in->doors_latched && subsys_ok && in->self_test_ok) {
                ctx->state = S02_STATE_READY;
            }
            break;

        case S02_STATE_READY:
            if (!in->doors_latched || !subsys_ok || !rocker_valid) {
                ctx->state = S02_STATE_CHECK;
                ctx->active_gear = S02_GEAR_N;
            } else if (in->req_trial && in->trial_confirm && fabsf(in->speed_kmh) < 0.2f &&
                       in->mapped_lane_ok && in->localization_ok && in->sensors_ok &&
                       mon_fresh && !in->monitor_veto && in->reserve_power_ok) {
                ctx->state = S02_STATE_TRIAL;
                ctx->active_gear = S02_GEAR_D;
            } else if (in->gear_req != S02_GEAR_N && fabsf(in->speed_kmh) < 0.5f && brake_active) {
                ctx->active_gear = in->gear_req;
                ctx->state = S02_STATE_MANUAL;
            }
            break;

        case S02_STATE_MANUAL:
            if (!in->doors_latched || !subsys_ok || !rocker_valid) {
                ctx->state = S02_STATE_STOP;
                ctx->restart_latched = true;
                ctx->active_gear = S02_GEAR_N;
            } else if (in->gear_req == S02_GEAR_N && fabsf(in->speed_kmh) < 0.5f) {
                ctx->state = S02_STATE_READY;
                ctx->active_gear = S02_GEAR_N;
            } else if ((ctx->active_gear == S02_GEAR_D && in->gear_req == S02_GEAR_R) ||
                       (ctx->active_gear == S02_GEAR_R && in->gear_req == S02_GEAR_D)) {
                /* Must pass through Neutral while stopped with brake */
                if (fabsf(in->speed_kmh) < 0.5f && brake_active) {
                    ctx->active_gear = S02_GEAR_N;
                    ctx->state = S02_STATE_READY;
                }
            }
            break;

        case S02_STATE_TRIAL:
            if (!in->doors_latched || !subsys_ok || !in->mapped_lane_ok ||
                !in->localization_ok || !in->sensors_ok || !mon_fresh ||
                in->monitor_veto || !in->reserve_power_ok) {
                ctx->state = S02_STATE_STOP;
                ctx->restart_latched = true;
                ctx->active_gear = S02_GEAR_N;
            } else if (brake_active && !in->req_trial) {
                ctx->state = (fabsf(in->speed_kmh) < 0.5f) ? S02_STATE_READY : S02_STATE_MANUAL;
            }
            break;
    }

    /* 6. Torque shaping & limits */
    bool drive_en = (ctx->state == S02_STATE_MANUAL || ctx->state == S02_STATE_TRIAL);
    float cmd_nm = 0.0f;

    if (!drive_en || brake_active || ctx->active_gear == S02_GEAR_N) {
        ctx->last_torque_nm = 0.0f;
        cmd_nm = 0.0f;
    } else {
        float target = drive_demand * S02_MAX_MOTOR_NM;
        float cap_kmh = (ctx->state == S02_STATE_TRIAL)
                            ? S02_MAX_TRIAL_KMH
                            : ((ctx->active_gear == S02_GEAR_R) ? S02_MAX_REV_KMH : S02_MAX_MANUAL_KMH);
        float abs_spd = fabsf(in->speed_kmh);
        if (abs_spd >= cap_kmh) {
            target = 0.0f;
        } else if (abs_spd > cap_kmh - 2.0f) {
            target *= clampf((cap_kmh - abs_spd) / 2.0f, 0.0f, 1.0f);
        }

        if (target > in->bms_disch_limit_nm) target = (in->bms_disch_limit_nm > 0.0f) ? in->bms_disch_limit_nm : 0.0f;

        /* Thermal derating */
        if (in->motor_temp_c >= 110.0f) {
            target = 0.0f;
        } else if (in->motor_temp_c > 80.0f) {
            float frac = clampf(1.0f - (in->motor_temp_c - 80.0f) / 30.0f, 0.15f, 1.0f);
            target *= frac;
        }

        /* Wet grip TCS */
        if (in->rear_slip_ratio > 0.12f) {
            float sf = clampf(1.0f - (in->rear_slip_ratio - 0.12f) * 3.0f, 0.25f, 1.0f);
            target *= sf;
        }

        /* Rate limit on rising demand; instant drop allowed */
        float step = S02_MAX_RATE_NM_PER_S * ((dt_s > 0.001f) ? dt_s : 0.001f);
        if (target > ctx->last_torque_nm) {
            cmd_nm = (target < ctx->last_torque_nm + step) ? target : (ctx->last_torque_nm + step);
        } else {
            cmd_nm = target;
        }
        ctx->last_torque_nm = cmd_nm;
        if (ctx->active_gear == S02_GEAR_R) cmd_nm = -cmd_nm;
    }

    ctx->fault_flags = flt;
    out.state = ctx->state;
    out.gear = ctx->active_gear;
    out.drive_enable = drive_en;
    out.automation_enable = (ctx->state == S02_STATE_TRIAL);
    out.torque_cmd_nm = cmd_nm;
    out.fault_flags = flt;
    return out;
}
