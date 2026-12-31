#ifndef __SRC_HALMET_DIGITAL_H__
#define __SRC_HALMET_DIGITAL_H__

#include "sensesp/sensors/sensor.h"

using namespace sensesp;

FloatProducer* ConnectTachoSender(int pin, String name,
                                  bool enable_signalk_output = true);
// active_low: the alarm is on when the input reads low.
BoolProducer* ConnectAlarmSender(int pin, String name,
                                 bool enable_signalk_output = true,
                                 bool active_low = false);

#endif
