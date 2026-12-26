// Verifies the firmware encoder/decoder and typed messages against the
// shared fixtures in `protocol/vehicle_frames.txt`, which the Python test
// suite checks against `MISSASI.vehicle` as well.
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

#include "MISSASI/messages.h"
#include "MISSASI/protocol.h"

namespace {

int g_failures = 0;

#define CHECK(cond)                                                          \
  do {                                                                       \
    if (!(cond)) {                                                           \
      std::fprintf(stderr, "FAIL: %s (%s:%d)\n", #cond, __FILE__, __LINE__); \
      ++g_failures;                                                          \
    }                                                                        \
  } while (0)

std::vector<std::uint8_t> FromHex(const std::string& hex) {
  std::vector<std::uint8_t> out;
  for (std::size_t i = 0; i + 1 < hex.size(); i += 2) {
    out.push_back(static_cast<std::uint8_t>(std::stoi(hex.substr(i, 2), nullptr, 16)));
  }
  return out;
}

std::vector<std::string> Split(const std::string& line) {
  std::vector<std::string> fields;
  std::stringstream stream(line);
  std::string field;
  while (std::getline(stream, field, '|')) fields.push_back(field);
  if (!line.empty() && line.back() == '|') fields.emplace_back();
  return fields;
}

MISSASI::VehicleMessage Typed(const std::string& name, std::uint16_t sequence) {
  if (name == "heartbeat") return MISSASI::MakeHeartbeat(sequence, 123456);
  if (name == "power_running") {
    return MISSASI::MakePowerState(sequence, MISSASI::PowerState::kRunning, true);
  }
  if (name == "power_fault_no_ignition") {
    return MISSASI::MakePowerState(sequence, MISSASI::PowerState::kFault, false);
  }
  if (name == "shutdown_request") return MISSASI::MakeShutdownRequest(sequence, 30);
  if (name == "diag_request") {
    MISSASI::VehicleMessage m;
    m.message_type = static_cast<std::uint8_t>(MISSASI::MessageType::kDiagRequest);
    m.sequence = sequence;
    m.payload = {0x00, 0x07, 0x01, 0x0C};
    return m;
  }
  if (name == "diag_response") {
    return MISSASI::MakeDiagnosticResponse(sequence, 7, MISSASI::DiagnosticStatus::kOk,
                                         {0x41, 0x0C, 0x1A, 0xF8});
  }
  return MISSASI::MakeShutdownAck(sequence);
}

}  // namespace

int main(int argc, char** argv) {
  if (argc != 2) {
    std::fprintf(stderr, "usage: test_shared_fixtures <vehicle_frames.txt>\n");
    return 2;
  }
  std::ifstream input(argv[1]);
  CHECK(input.is_open());
  std::string line;
  int cases = 0;
  while (std::getline(input, line)) {
    if (line.empty() || line[0] == '#') continue;
    const auto fields = Split(line);
    CHECK(fields.size() == 5);
    if (fields.size() != 5) continue;
    ++cases;
    const auto sequence = static_cast<std::uint16_t>(std::stoi(fields[2]));
    const auto frame = FromHex(fields[4]);

    const MISSASI::VehicleMessage built = Typed(fields[0], sequence);
    CHECK(built.message_type == std::stoi(fields[1]));
    CHECK(built.payload == FromHex(fields[3]));
    CHECK(MISSASI::EncodeMessage(built) == frame);

    MISSASI::VehicleMessageDecoder decoder;
    const auto decoded = decoder.Feed(frame.data(), frame.size());
    CHECK(decoded.size() == 1);
    if (decoded.size() == 1) {
      CHECK(decoded[0].sequence == sequence);
      CHECK(decoded[0].payload == FromHex(fields[3]));
    }
  }
  CHECK(cases == 7);

  std::uint16_t id = 0;
  std::uint8_t service = 0, pid = 0;
  bool has_pid = false;
  MISSASI::VehicleMessage req;
  req.message_type = static_cast<std::uint8_t>(MISSASI::MessageType::kDiagRequest);
  req.payload = {0x00, 0x07, 0x01, 0x0C};
  CHECK(MISSASI::ParseDiagnosticRequest(req, &id, &service, &has_pid, &pid));
  CHECK(id == 7 && service == 1 && has_pid && pid == 0x0C);
  req.payload = {0x00, 0x07, 0x03};
  CHECK(MISSASI::ParseDiagnosticRequest(req, &id, &service, &has_pid, &pid) && !has_pid);
  for (std::uint8_t bad : {0x04, 0x08, 0x10, 0x27, 0x2E, 0x31, 0x34, 0x3B}) {
    req.payload = {0x00, 0x07, bad, 0x00};
    CHECK(!MISSASI::ParseDiagnosticRequest(req, &id, &service, &has_pid, &pid));
  }
  req.payload = {0x00, 0x07, 0x01};
  CHECK(!MISSASI::ParseDiagnosticRequest(req, &id, &service, &has_pid, &pid));
  req.payload = {0x00, 0x07, 0x03, 0x00};
  CHECK(!MISSASI::ParseDiagnosticRequest(req, &id, &service, &has_pid, &pid));

  MISSASI::VehicleMessage bad = MISSASI::MakePowerState(1, MISSASI::PowerState::kRunning, true);
  bad.payload[0] = 10;
  MISSASI::PowerState state;
  bool ignition = false;
  CHECK(!MISSASI::ParsePowerState(bad, &state, &ignition));
  CHECK(MISSASI::ParsePowerState(
      MISSASI::MakePowerState(1, MISSASI::PowerState::kSleeping, true), &state, &ignition));
  CHECK(state == MISSASI::PowerState::kSleeping && ignition);
  CHECK(MISSASI::IsShutdownAck(MISSASI::MakeShutdownAck(9)));
  CHECK(!MISSASI::IsShutdownAck(MISSASI::MakeHeartbeat(9, 1)));

  if (g_failures == 0) {
    std::printf("test_shared_fixtures: all checks passed\n");
    return 0;
  }
  return 1;
}
