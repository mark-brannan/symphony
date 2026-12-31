#ifndef HALMET_DIP_GATE_H_
#define HALMET_DIP_GATE_H_

// Free of Arduino so it builds on the host: test/bdd/test_dip_gate.py.

#include <cstdint>

namespace halmet {

// Picks which battery voltage readings to send: all of them during a dip (an
// engine start, or any 0.5 V drop that holds: an engine stop sends every
// reading until kMaxDipMs), otherwise one every 500 ms. The limits are the
// guesses in research/start-battery/contract.md.
class DipGate {
 public:
  static constexpr int kMeanReadings = 20;  // 1 s at a reading every 50 ms
  static constexpr float kDipVolts = 0.5f;
  static constexpr uint32_t kIdleMs = 500;
  static constexpr uint32_t kRecoveredMs = 2000;
  static constexpr uint32_t kMaxDipMs = 30000;

  // True if this reading is to be sent.
  bool Update(float volts, uint32_t now_ms) {
    if (dipping_) {
      if (volts <= start_volts_ - kDipVolts) {
        recovering_ = false;
      } else if (!recovering_) {
        recovering_ = true;
        recovering_since_ = now_ms;
      }
      if ((recovering_ && now_ms - recovering_since_ >= kRecoveredMs) ||
          now_ms - dip_since_ >= kMaxDipMs) {
        dipping_ = false;
        // The mean restarts at this level: a drop that outlasts kMaxDipMs is
        // not caught again, and a re-crank a moment from now is.
        for (float& v : recent_) v = volts;
      }
      return Send(now_ms);
    }
    if (count_ >= kMeanReadings && volts <= Mean() - kDipVolts) {
      dipping_ = true;
      recovering_ = false;
      dip_since_ = now_ms;
      start_volts_ = Mean();
      return Send(now_ms);
    }
    recent_[next_] = volts;
    next_ = (next_ + 1) % kMeanReadings;
    if (count_ < kMeanReadings) count_++;
    if (sent_any_ && now_ms - last_sent_ < kIdleMs) return false;
    return Send(now_ms);
  }

 private:
  bool Send(uint32_t now_ms) {
    sent_any_ = true;
    last_sent_ = now_ms;
    return true;
  }
  float Mean() const {
    float sum = 0;
    for (float v : recent_) sum += v;
    return sum / kMeanReadings;
  }

  float recent_[kMeanReadings]{};
  int next_ = 0, count_ = 0;
  bool dipping_ = false, recovering_ = false, sent_any_ = false;
  float start_volts_ = 0;
  uint32_t dip_since_ = 0, recovering_since_ = 0, last_sent_ = 0;
};

}  // namespace halmet

#endif
