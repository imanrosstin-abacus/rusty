// What the Pi may tell the ESP32 to do. Without Arduino, so that test/test_command.cpp can check it on any computer.
#pragma once
#include <stddef.h>
#include <stdio.h>

static const int MAX_SPEED = 100;       // percent, forward. Backward is negative
static const int STOP_US = 1500;        // the servo signal that means "stand still"
static const int FULL_SPEED_US = 500;   // added to it for full speed forward

struct Command {
  int left;
  int right;
};

// Only exactly {"type":"drive","left":50,"right":-50} counts, with whole numbers from -100 to 100.
inline bool parseCommand(const char *line, Command &command) {
  int left, right;
  if (sscanf(line, "{\"type\":\"drive\",\"left\":%4d,\"right\":%4d}", &left, &right) != 2) return false;
  if (left < -MAX_SPEED || left > MAX_SPEED || right < -MAX_SPEED || right > MAX_SPEED) return false;
  // Written again, it must be the same. So a line with a missing end, or with anything after it, doesn't count
  char again[64];
  snprintf(again, sizeof again, "{\"type\":\"drive\",\"left\":%d,\"right\":%d}", left, right);
  const char *a = again;
  while (*a && *a == *line) a++, line++;
  if (*a != *line) return false;
  command = {left, right};
  return true;
}

inline int pulseUs(int speed) { return STOP_US + speed * FULL_SPEED_US / MAX_SPEED; }

// Collects the characters of a line. A line that is too long is given as broken, once.
class LineReader {
 public:
  // True when a line is complete. Then `line()` has it, or "" if it was too long.
  bool add(char c) {
    if (c == '\r') return false;
    if (c != '\n') {
      if (length_ < sizeof buffer_ - 1) buffer_[length_++] = c;
      else tooLong_ = true;
      return false;
    }
    buffer_[tooLong_ ? 0 : length_] = '\0';
    const bool complete = length_ > 0;  // an empty line means nothing
    length_ = 0;
    tooLong_ = false;
    return complete;
  }
  const char *line() const { return buffer_; }

 private:
  char buffer_[64];
  size_t length_ = 0;
  bool tooLong_ = false;
};
