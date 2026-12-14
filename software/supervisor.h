#pragma once
#include <stdbool.h>
#include <stdint.h>

// One sample every millisecond. Input booleans describe validated signals.
typedef enum { STANDBY, STARTING, BOOT, READY, ARMING, PRECHARGE, JOIN, RUN, CHARGING,
               ESTOP, SHUTDOWN, OFF_WAIT, FAULT } State;
typedef struct {
    bool button, arm, drive, vacuum;
    bool stop_loop_ok, port_empty, watchdog_ok, trip_clear, thermal_ok;
    bool five_ok, pre_on, main_on, dump_event;
    bool supplies_ok, reset_released, shutdown_request, both_halted;
    bool jetson_fresh, pi_fresh, sense_valid;
    int32_t pack_mv, bus_mv;
} Inputs;
typedef struct {
    State state;
    uint32_t age, open_ms, good_ms;
    uint32_t stable_ms, nx_ms;
    bool nx, vacuum_blocked, service;
    bool last_arm, last_button, residual, forced_off;
} Controller;
typedef struct {
    bool rails, jetson_en, carrier_io, shutdown_linux;
    bool arm_level, main, pre, vacuum, bleed;
} Outputs;
Outputs tick(Controller *, Inputs);
