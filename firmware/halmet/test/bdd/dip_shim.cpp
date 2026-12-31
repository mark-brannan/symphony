// A C face on halmet::DipGate for ctypes.

#include "dip_gate.h"

extern "C" {
void* gate_new() { return new halmet::DipGate(); }
void gate_free(void* g) { delete static_cast<halmet::DipGate*>(g); }
int gate_update(void* g, float volts, uint32_t now_ms) {
  return static_cast<halmet::DipGate*>(g)->Update(volts, now_ms);
}
}
