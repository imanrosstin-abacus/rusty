// Run it, from the folder esp32: c++ -std=c++11 -Wall -Wextra test/test_command.cpp -o /tmp/test_command && /tmp/test_command
#include "../src/command.h"
#include <string>

static int failures = 0;

static void check(bool ok, const std::string &what) {
  if (ok) return;
  failures++;
  printf("FAILED: %s\n", what.c_str());
}

int main() {
  Command command = {7, 7};
  const std::string start = "{\"type\":\"drive\",\"left\":";
  check(parseCommand((start + "50,\"right\":-50}").c_str(), command) && command.left == 50 && command.right == -50, "a command");
  check(parseCommand((start + "-100,\"right\":100}").c_str(), command) && command.left == -100 && command.right == 100, "the limits");
  check(parseCommand((start + "0,\"right\":0}").c_str(), command) && command.left == 0 && command.right == 0, "standing still");

  command = {7, 7};
  for (const std::string &bad : {
           std::string(""), std::string("hello"), start, start + "50}", start + "50,\"right\":50", start + "50,\"right\":5",
           start + "50,\"right\":50}x", start + "50,\"right\":50}{", start + "101,\"right\":0}", start + "0,\"right\":-101}",
           start + "99999999999,\"right\":0}", start + "1000,\"right\":0}", start + "5.5,\"right\":0}", start + "\"5\",\"right\":0}",
           start + "null,\"right\":0}", start + " 50,\"right\":0}", start + "+50,\"right\":0}", start + "050,\"right\":0}",
           start + "-0,\"right\":0}", std::string("{\"type\":\"stop\",\"left\":50,\"right\":50}")}) {
    check(!parseCommand(bad.c_str(), command), "should be refused: " + bad);
  }
  check(command.left == 7 && command.right == 7, "a refused line changes nothing");

  check(pulseUs(0) == 1500 && pulseUs(100) == 2000 && pulseUs(-100) == 1000 && pulseUs(50) == 1750, "the servo signal");

  LineReader reader;
  std::string lines;
  for (char c : std::string("ab\r\n\n\ncd\n") + std::string(63, 'x') + "\n" + std::string(500, 'y') + "\nef\n") {
    if (reader.add(c)) lines += std::string(reader.line()) + "|";
  }
  check(lines == "ab|cd|" + std::string(63, 'x') + "||ef|", "lines: " + lines);

  puts(failures ? "There are failures" : "All passed");
  return failures ? 1 : 0;
}
