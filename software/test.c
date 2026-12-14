#include "supervisor.h"
#include <assert.h>
#include <stdio.h>

static Controller s;
static Inputs i;
static Outputs step(int n) {
    Outputs o = {0};
    while (n--) {
        o = tick(&s, i);
        assert(!(o.pre && o.main) || s.state==JOIN);
        assert(!(o.pre || o.main) || o.arm_level);
        if (!i.port_empty || !i.stop_loop_ok || !i.watchdog_ok ||
            !i.trip_clear || !i.thermal_ok || !i.pi_fresh || !i.jetson_fresh)
            assert(!o.main && !o.pre);
        if (!i.port_empty) assert(!o.vacuum);
    }
    return o;
}
static void ready(void) {
    s = (Controller){0};
    i = (Inputs){.button=true,.pack_mv=46800,.port_empty=true,.stop_loop_ok=true,
        .trip_clear=true,.thermal_ok=true,.watchdog_ok=true,.sense_valid=true,
        .jetson_fresh=true,.pi_fresh=true,.drive=true,.vacuum=true};
    assert(!step(1).rails);
    i.button=false;
    assert(!step(100).jetson_en && s.state==BOOT);
    i.five_ok=i.supplies_ok=true;
    assert(!step(99).jetson_en);
    assert(!step(1).carrier_io);
    i.reset_released=true;
    assert(step(1).carrier_io && s.state==READY);
}
static void run(void) {
    ready();
    i.arm=true;
    assert(step(1).arm_level && s.state==ARMING);
    assert(step(1).pre);
    i.pre_on=true;
    i.bus_mv=46200;
    assert(step(2).pre);
    assert(step(1).main && s.state==JOIN);
    i.main_on=true;
    assert(step(1).main && s.state==RUN);
    i.pre_on=false;
}
int main(void) {
    run();
    i.stop_loop_ok=false;
    assert(step(1).vacuum && s.state==ESTOP);
    i.port_empty=false;
    assert(step(1).rails && s.state==CHARGING);
    i.bus_mv=0;
    i.main_on=false;
    i.port_empty=i.stop_loop_ok=true;
    assert(!step(1).vacuum);
    i.vacuum=false; step(1); i.vacuum=true;assert(step(1).vacuum);
    assert(!step(20).pre && s.state==READY);
    i.arm=false;
    step(1);
    i.arm=true;
    assert(step(1).arm_level && s.state==ARMING);
    assert(step(1).pre);
    i.pre_on=true;
    assert(!step(25).pre && s.state==FAULT);
    run();
    i.drive=false;
    assert(step(1).bleed);
    step(2000);
    assert(s.residual && s.state==FAULT);
    for (int phase=0;phase<2;phase++) {
        for (int mask=1;mask<256;mask++) {
            if (phase) run();
            else { ready(); i.arm=true; step(2); i.pre_on=true; }
            i.port_empty=!(mask&1);
            i.stop_loop_ok=!(mask&2);
            i.watchdog_ok=!(mask&4);
            i.trip_clear=!(mask&8);
            i.thermal_ok=!(mask&16);
            i.pi_fresh=!(mask&32);
            i.jetson_fresh=!(mask&64);
            i.sense_valid=!(mask&128);
            Outputs o=step(1);
            assert(!o.main && !o.pre);
        }
    }
    run();
    i.button=true;
    assert(step(1).shutdown_linux);
    i.bus_mv=0;
    i.both_halted=true;
    assert(!step(1).jetson_en);
    i.reset_released=false;
    assert(!step(100).rails && !s.forced_off);
    ready();
    i.button=true;
    step(30001);
    assert(s.forced_off);
    ready();
    i.shutdown_request=true;
    assert(!step(1).jetson_en);
    i.shutdown_request=false;
    assert(!step(100).jetson_en);
    run();
    i.drive=i.arm=false;
    assert(!step(1).arm_level);
    i.bus_mv=0; i.main_on=false; step(10);
    i.drive=i.arm=true;
    assert(step(2).pre);
    i.pre_on=true;
    i.bus_mv=45729; assert(!step(3).main);
    i.bus_mv=45730; assert(step(3).main);
    assert(!step(1).main && s.state==FAULT); // no MAIN_ON feedback
    run(); i.dump_event=true;
    assert(!step(1).main && s.service);
    run(); i.five_ok=false;
    assert(!step(1).jetson_en);
    ready(); i.arm=true; step(2);
    assert(!step(1).pre && s.state==FAULT); // no PRE_ON feedback
    s=(Controller){0}; i.shutdown_request=i.button=true;
    step(1); i.button=false;
    assert(step(100).rails && !s.nx);
    i.reset_released=false;
    i.shutdown_request=false; step(80);
    i.shutdown_request=true; step(1); i.shutdown_request=false;
    assert(!step(99).jetson_en);
    assert(step(1).jetson_en);
    step(2000); assert(s.state==FAULT);
    puts("E1 host supervisor passed (510 inhibit combinations + sequences)");
}
