#include "supervisor.h"

static void enter(Controller *s, State next) {
    s->state = next;
    s->age = s->good_ms = 0;
}

// Host reference only. Outputs are requests. PRE_ON and MAIN_ON are
// logic readbacks, not independent measurements of FET conduction.
Outputs tick(Controller *s, Inputs i) {
    bool edge = i.arm && !s->last_arm;
    bool press = i.button && !s->last_button;
    s->last_arm = i.arm;
    s->last_button = i.button;
    if (s->age < 120000) s->age++;
    s->service |= i.dump_event; // production must persist EXTI events to FRAM
    if (!i.port_empty || !i.watchdog_ok) s->vacuum_blocked = true;
    else if (!i.vacuum) s->vacuum_blocked = false;
    bool valid = i.sense_valid && i.thermal_ok && i.pack_mv >= 39000 &&
                 i.pack_mv <= 54600 && i.bus_mv >= 0 && i.bus_mv < 60000;
    bool healthy = valid && i.watchdog_ok && i.trip_clear;
    bool fresh = i.jetson_fresh && i.pi_fresh;
    bool connected = s->state >= ARMING && s->state <= RUN;
    if (connected) s->open_ms = 0;
    else if (s->open_ms < 2000) s->open_ms++;
    if (s->open_ms >= 2000 && i.sense_valid && i.bus_mv > 5000)
        s->residual = true;
    // SHUTDOWN_N is a shared active-low veto. It is low with SYS12 off.
    bool rails_valid = i.supplies_ok && i.five_ok && !i.shutdown_request;
    bool lost = s->nx && (!rails_valid || !i.watchdog_ok);
    if (lost) s->nx = false;
    if (s->state == STANDBY) {
        if (press && healthy) enter(s, STARTING);
    } else if (s->state == OFF_WAIT) {
        if (s->age >= 100 && !i.reset_released) enter(s, STANDBY);
    } else if (s->state == SHUTDOWN) {
        if (i.both_halted || s->age >= 30000) {
            s->forced_off |= !i.both_halted;
            s->nx = false;
            enter(s, OFF_WAIT);
        }
    } else if (s->state == STARTING) {
        if (press || !healthy) enter(s, STANDBY);
        else if (s->age >= 100) {
            s->stable_ms = s->nx_ms = 0;
            enter(s, BOOT);
        }
    } else if (press || lost) {
        enter(s, SHUTDOWN);
    } else if (s->state != FAULT) {
        if (!healthy || s->residual || s->service ||
            (s->state != BOOT && (!s->nx || !i.reset_released)) ||
            (connected && !fresh)) enter(s, FAULT);
        else if (s->state == BOOT) {
            if (!rails_valid) s->stable_ms = 0;
            else if (!s->nx && ++s->stable_ms >= 100) s->nx = true;
            if (s->nx && i.reset_released && fresh)
                enter(s, !i.port_empty ? CHARGING : !i.stop_loop_ok ? ESTOP : READY);
            else if (s->age >= 90000 || (s->nx && !i.reset_released && ++s->nx_ms >= 2000))
                enter(s, FAULT);
        } else if (!i.port_empty) enter(s, CHARGING);
        else if (!i.stop_loop_ok) enter(s, ESTOP);
        else if (s->state == CHARGING || s->state == ESTOP) enter(s, READY);
        else if (s->state == READY) {
            if (edge && i.drive && fresh && i.bus_mv < 5000 && !i.main_on && !i.pre_on)
                enter(s, ARMING);
        } else if (!i.drive) enter(s, READY);
        else if (s->state == ARMING) {
            enter(s, i.bus_mv < 5000 && !i.main_on && !i.pre_on ? PRECHARGE : FAULT);
        } else if (s->state == PRECHARGE) {
            int32_t delta = i.pack_mv - i.bus_mv;
            if (!i.pre_on || i.main_on || s->age >= 25 || delta < -1070) enter(s, FAULT);
            else if (delta > 1070) s->good_ms = 0;
            else if (++s->good_ms >= 3) enter(s, JOIN);
        } else if (s->state == JOIN || s->state == RUN) {
            if (!i.main_on || i.bus_mv < 30000) enter(s, FAULT);
            else if (s->state == JOIN) enter(s, RUN);
        }
    }
    State q = s->state;
    bool permit = healthy && i.port_empty && i.stop_loop_ok && fresh && i.drive && !s->service;
    Outputs o = {0};
    o.rails = q != STANDBY && q != STARTING;
    o.jetson_en = s->nx;
    o.carrier_io = s->nx && i.reset_released;
    o.shutdown_linux = q == SHUTDOWN;
    o.arm_level = permit && q >= ARMING && q <= RUN;
    o.main = permit && (q == JOIN || q == RUN);
    o.pre = permit && (q == PRECHARGE || q == JOIN);
    o.vacuum = healthy && !s->vacuum_blocked && i.port_empty && i.jetson_fresh &&
               i.vacuum && (q == READY || q == RUN || q == ESTOP);
    o.bleed = !o.main && !o.pre && i.bus_mv > 5000;
    return o;
}
