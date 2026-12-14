
/* Example QNX 8.0 target application: a real-time sensor service.
 * Builds with the QNX SDP 8.0 qcc toolchain (QNX Everywhere) for
 * aarch64 / x86_64, runs on QEMU or Raspberry Pi 5.
 * Uses QNX native message passing (ChannelCreate/MsgReceive/MsgReply),
 * pulses for timer expiry, and SCHED_FIFO priorities - the primitives
 * QNX Deadline Lens looks for as genuine QNX evidence. */
#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#include <sched.h>
#include <time.h>
#include <sys/neutrino.h>
#include <sys/dispatch.h>
#include <sys/siginfo.h>

#define PULSE_CODE_TIMER (_PULSE_CODE_MINAVAIL + 1)

static void set_fifo_priority(int prio) {
    struct sched_param sp = { .sched_priority = prio };
    pthread_setschedparam(pthread_self(), SCHED_FIFO, &sp);
}

int main(void) {
    set_fifo_priority(30);                 /* sensor thread: high, fixed */
    name_attach_t *attach = name_attach(NULL, "sensor_service", 0);
    if (!attach) { perror("name_attach"); return 1; }

    struct sigevent ev;
    SIGEV_PULSE_INIT(&ev, attach->chid, SIGEV_PULSE_PRIO_INHERIT,
                     PULSE_CODE_TIMER, 0);
    timer_t timer;
    TimerCreate(CLOCK_REALTIME, &ev, &timer);
    struct itimerspec its = { .it_interval = {0, 1000000},   /* 1 ms */
                              .it_value    = {0, 1000000} };
    timer_settime(timer, 0, &its, NULL);

    for (;;) {
        struct _pulse pulse;
        int rcvid = MsgReceive(attach->chid, &pulse, sizeof(pulse), NULL);
        if (rcvid == 0 && pulse.code == PULSE_CODE_TIMER) {
            /* sample sensor, publish reading; budget: 400 us of 1 ms */
        } else if (rcvid > 0) {
            MsgReply(rcvid, 0, NULL, 0);
        }
    }
}
