#include <assert.h>
#include <math.h>
#include <stdio.h>
#include "silver02_vcu.h"
#include "silver02_monitor.h"

static s02_vcu_inputs_t base_vcu_in(void) {
    s02_vcu_inputs_t in = {0};
    in.now_ms = 1000;
    in.key_on = true;
    in.auth_enable = true;
    in.rocker_a = 0.0f;
    in.rocker_b = 0.0f;
    in.brake_paddle = 0.3f;
    in.brake_switch = true;
    in.input_supply_ok = true;
    in.input_ts_ms = 990;
    in.bms_ts_ms = 950;
    in.bms_ready = true;
    in.inverter_ready = true;
    in.isolation_ok = true;
    in.doors_latched = true;
    in.charge_plug = false;
    in.estop_pressed = false;
    in.monitor_veto = false;
    in.monitor_ts_ms = 970;
    in.self_test_ok = true;
    in.gear_req = S02_GEAR_N;
    in.req_trial = false;
    in.trial_confirm = false;
    in.mapped_lane_ok = true;
    in.localization_ok = true;
    in.sensors_ok = true;
    in.reserve_power_ok = true;
    in.speed_kmh = 0.0f;
    in.bms_disch_limit_nm = 55.0f;
    in.motor_temp_c = 40.0f;
    in.rear_slip_ratio = 0.02f;
    return in;
}

static s02_mon_input_t base_mon_in(void) {
    s02_mon_input_t in = {0};
    in.now_ms = 1000;
    in.planner_hb_ms = 980;
    in.plan_ts_ms = 960;
    in.speed_kmh = 8.0f;
    in.req_speed_kmh = 8.0f;
    in.req_accel_ms2 = 0.5f;
    in.req_steer_rad = 0.1f;
    in.req_curvature_1_m = 0.05f;
    in.free_corridor_m = 10.0f;
    in.inside_geofence = true;
    in.doors_latched = true;
    in.loc_uncertainty_m = 0.10f;
    in.sensors_healthy = true;
    in.indep_obstacle_clear = true;
    return in;
}

int main(void) {
    /* 1. VCU OFF -> CHECK -> READY -> MANUAL */
    s02_vcu_ctx_t vcu;
    s02_vcu_init(&vcu);
    s02_vcu_inputs_t in = base_vcu_in();
    s02_vcu_outputs_t out = s02_vcu_step(&vcu, &in, 0.01f);
    assert(out.state == S02_STATE_CHECK && !out.drive_enable);

    out = s02_vcu_step(&vcu, &in, 0.01f);
    assert(out.state == S02_STATE_READY && !out.drive_enable);

    in.gear_req = S02_GEAR_D;
    out = s02_vcu_step(&vcu, &in, 0.01f);
    assert(out.state == S02_STATE_MANUAL && out.drive_enable && out.torque_cmd_nm == 0.0f);

    /* Release brake & press rocker -> positive torque */
    in.brake_paddle = 0.0f;
    in.brake_switch = false;
    in.rocker_a = 0.5f;
    in.rocker_b = 0.5f;
    out = s02_vcu_step(&vcu, &in, 0.1f);
    assert(out.torque_cmd_nm > 0.0f && out.torque_cmd_nm <= 55.0f);

    /* 2. E19 brake override cancels torque immediately & latches conflict */
    in.brake_switch = true;
    out = s02_vcu_step(&vcu, &in, 0.01f);
    assert(out.torque_cmd_nm == 0.0f && vcu.conflict_latched);

    in.brake_switch = false; /* Still non-neutral -> must remain latched! */
    out = s02_vcu_step(&vcu, &in, 0.01f);
    assert(out.torque_cmd_nm == 0.0f && vcu.conflict_latched);

    in.rocker_a = 0.0f;
    in.rocker_b = 0.0f;
    out = s02_vcu_step(&vcu, &in, 0.01f);
    assert(!vcu.conflict_latched);

    /* 3. E19 rocker mismatch cuts torque */
    in.rocker_a = 0.5f;
    in.rocker_b = 0.1f;
    out = s02_vcu_step(&vcu, &in, 0.01f);
    assert(out.torque_cmd_nm == 0.0f && (out.fault_flags & S02_FLT_INPUT_MISMATCH));

    /* 4. Door open during MANUAL -> STOP + restart latch */
    in = base_vcu_in();
    in.doors_latched = false;
    out = s02_vcu_step(&vcu, &in, 0.01f);
    assert(out.state == S02_STATE_STOP && vcu.restart_latched && !out.drive_enable);

    /* 5. Charge plug inhibits drive */
    s02_vcu_init(&vcu);
    in = base_vcu_in();
    in.charge_plug = true;
    out = s02_vcu_step(&vcu, &in, 0.01f);
    assert(out.state == S02_STATE_CHARGE && !out.drive_enable);

    /* 6. E19 stale input >30 ms -> zero torque */
    s02_vcu_init(&vcu);
    in = base_vcu_in();
    in.input_ts_ms = 900; /* 100 ms old */
    out = s02_vcu_step(&vcu, &in, 0.01f);
    assert((out.fault_flags & S02_FLT_INPUT_STALE) && out.torque_cmd_nm == 0.0f);

    /* 7. Independent Safety Monitor tests */
    s02_mon_ctx_t mon;
    s02_mon_init(&mon);
    s02_mon_input_t min = base_mon_in();
    s02_mon_verdict_t mv = s02_mon_eval(&mon, &min);
    assert(!mv.veto && mv.permitted_speed_kmh > 7.5f);

    /* Heartbeat lost >60 ms -> veto latch */
    min.planner_hb_ms = 900;
    mv = s02_mon_eval(&mon, &min);
    assert(mv.veto && mv.safe_stop_req && (mv.reason_bits & S02_VETO_HB_LOST));

    /* Cannot clear while moving */
    assert(!s02_mon_clear_latch(&mon, false, true));
    assert(s02_mon_clear_latch(&mon, true, true));

    /* Stopping envelope check (10 km/h needs 5.27 m > 4.0 m) */
    min = base_mon_in();
    min.speed_kmh = 10.0f;
    min.free_corridor_m = 4.0f;
    mv = s02_mon_eval(&mon, &min);
    assert(mv.veto && (mv.reason_bits & S02_VETO_STOP_ENVELOPE));

    /* Door open check */
    s02_mon_init(&mon);
    min = base_mon_in();
    min.doors_latched = false;
    mv = s02_mon_eval(&mon, &min);
    assert(mv.veto && (mv.reason_bits & S02_VETO_DOOR));

    printf("ALL C FIRMWARE TESTS PASSED (VCU + SAFETY MONITOR)!\n");
    return 0;
}
