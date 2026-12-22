#ifndef SILVER02_VCU_H
#define SILVER02_VCU_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Silver 02 A01 E10 Motion States */
typedef enum {
    S02_STATE_OFF = 0,
    S02_STATE_CHECK = 1,
    S02_STATE_READY = 2,
    S02_STATE_MANUAL = 3,
    S02_STATE_TRIAL = 4,
    S02_STATE_STOP = 5,
    S02_STATE_CHARGE = 6
} s02_state_t;

typedef enum {
    S02_GEAR_N = 0,
    S02_GEAR_D = 1,
    S02_GEAR_R = 2
} s02_gear_t;

/* E12 Timing Constants (ms) */
#define S02_MAX_INPUT_AGE_MS     30U
#define S02_MAX_BMS_AGE_MS       150U
#define S02_MAX_WHEEL_AGE_MS     40U
#define S02_MAX_TRAJ_AGE_MS      100U
#define S02_MAX_MONITOR_AGE_MS   60U

/* Powertrain Limits (A01 E03/E04/E10/E14) */
#define S02_MAX_MOTOR_NM         55.0f
#define S02_MAX_MANUAL_KMH       45.0f
#define S02_MAX_TRIAL_KMH        10.0f
#define S02_MAX_REV_KMH          8.0f
#define S02_DEADBAND             0.05f
#define S02_MISMATCH_TOL         0.08f
#define S02_MAX_RATE_NM_PER_S    90.0f

typedef struct {
    uint32_t now_ms;
    bool key_on;
    bool auth_enable;
    float rocker_a;              /* [-1.0, 1.0] */
    float rocker_b;              /* [-1.0, 1.0] */
    float brake_paddle;          /* [0.0, 1.0] */
    bool brake_switch;
    bool input_supply_ok;
    uint32_t input_ts_ms;
    uint32_t bms_ts_ms;
    bool bms_ready;
    bool inverter_ready;
    bool isolation_ok;
    bool doors_latched;
    bool charge_plug;
    bool estop_pressed;
    bool monitor_veto;
    uint32_t monitor_ts_ms;
    bool self_test_ok;
    s02_gear_t gear_req;
    bool req_trial;
    bool trial_confirm;
    bool mapped_lane_ok;
    bool localization_ok;
    bool sensors_ok;
    bool reserve_power_ok;
    float speed_kmh;
    float bms_disch_limit_nm;
    float motor_temp_c;
    float rear_slip_ratio;
} s02_vcu_inputs_t;

typedef struct {
    s02_state_t state;
    s02_gear_t active_gear;
    bool restart_latched;
    bool conflict_latched;
    float last_torque_nm;
    uint16_t fault_flags;
} s02_vcu_ctx_t;

typedef struct {
    s02_state_t state;
    s02_gear_t gear;
    bool drive_enable;
    bool automation_enable;
    float torque_cmd_nm;
    uint16_t fault_flags;
} s02_vcu_outputs_t;

/* Fault bit flags */
#define S02_FLT_ESTOP            (1U << 0)
#define S02_FLT_MONITOR_VETO     (1U << 1)
#define S02_FLT_PLUG_CONFLICT    (1U << 2)
#define S02_FLT_DOOR_OPEN        (1U << 3)
#define S02_FLT_INPUT_STALE      (1U << 4)
#define S02_FLT_INPUT_MISMATCH   (1U << 5)
#define S02_FLT_BRAKE_OVERRIDE   (1U << 6)
#define S02_FLT_BMS_STALE        (1U << 7)
#define S02_FLT_MONITOR_STALE    (1U << 8)
#define S02_FLT_SUBSYS_NOT_READY (1U << 9)

void s02_vcu_init(s02_vcu_ctx_t *ctx);
s02_vcu_outputs_t s02_vcu_step(s02_vcu_ctx_t *ctx, const s02_vcu_inputs_t *in, float dt_s);

#ifdef __cplusplus
}
#endif

#endif /* SILVER02_VCU_H */
