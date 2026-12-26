// Host-executable unit tests for `MISSASI::protocol`. No Arduino/ESP-IDF
// dependency: compiles and runs with a plain C++17 toolchain (see
// `firmware/tools/run_native_tests.sh`), so these checks can be verified in
// any environment without physical hardware or a device-specific toolchain.
#include "MISSASI/protocol.h"

#include <cstdio>
#include <cstdlib>
#include <vector>

namespace {

int g_failures = 0;

#define CHECK(cond)                                                              \
  do {                                                                           \
    if (!(cond)) {                                                               \
      std::fprintf(stderr, "FAIL: %s (%s:%d)\n", #cond, __FILE__, __LINE__);     \
      ++g_failures;                                                              \
    }                                                                            \
  } while (0)

void TestEncodeDecodeRoundTrip() {
  MISSASI::VehicleMessage message{42, 7, {1, 2, 3, 4}, MISSASI::kProtocolVersion};
  const char* error = nullptr;
  CHECK(MISSASI::ValidateMessage(message, &error));
  const std::vector<std::uint8_t> frame = MISSASI::EncodeMessage(message);

  MISSASI::VehicleMessageDecoder decoder;
  const auto decoded = decoder.Feed(frame.data(), frame.size());
  CHECK(decoded.size() == 1);
  if (decoded.size() == 1) {
    CHECK(decoded[0].message_type == 42);
    CHECK(decoded[0].sequence == 7);
    CHECK(decoded[0].payload.size() == 4);
    CHECK(decoded[0].version == MISSASI::kProtocolVersion);
  }
}

void TestDecoderHandlesFragmentedReads() {
  MISSASI::VehicleMessage message{1, 100, {9, 9}, MISSASI::kProtocolVersion};
  const std::vector<std::uint8_t> frame = MISSASI::EncodeMessage(message);

  MISSASI::VehicleMessageDecoder decoder;
  std::vector<MISSASI::VehicleMessage> all;
  for (std::size_t i = 0; i < frame.size(); ++i) {
    auto chunk = decoder.Feed(&frame[i], 1);
    all.insert(all.end(), chunk.begin(), chunk.end());
  }
  CHECK(all.size() == 1);
}

void TestDecoderRejectsBadCrc() {
  MISSASI::VehicleMessage message{1, 1, {1}, MISSASI::kProtocolVersion};
  std::vector<std::uint8_t> frame = MISSASI::EncodeMessage(message);
  frame.back() ^= 0xFF;  // Corrupt the CRC.

  MISSASI::VehicleMessageDecoder decoder;
  const auto decoded = decoder.Feed(frame.data(), frame.size());
  CHECK(decoded.empty());
}

void TestDecoderResynchronizesAfterGarbage() {
  MISSASI::VehicleMessage message{2, 2, {5, 6}, MISSASI::kProtocolVersion};
  std::vector<std::uint8_t> frame = MISSASI::EncodeMessage(message);
  std::vector<std::uint8_t> input = {0xDE, 0xAD, 0xBE, 0xEF};
  input.insert(input.end(), frame.begin(), frame.end());

  MISSASI::VehicleMessageDecoder decoder;
  const auto decoded = decoder.Feed(input.data(), input.size());
  CHECK(decoded.size() == 1);
}

void TestDecoderRejectsOversizedPayloadLength() {
  // Hand-craft a header claiming a payload larger than the protocol limit.
  std::vector<std::uint8_t> input = {
      'K', 'P', MISSASI::kProtocolVersion, 0, 0, 0, 0xFF, 0xFF,
  };
  MISSASI::VehicleMessageDecoder decoder;
  const auto decoded = decoder.Feed(input.data(), input.size());
  CHECK(decoded.empty());
}

void TestValidateMessageRejectsOversizedPayload() {
  MISSASI::VehicleMessage message;
  message.payload.resize(MISSASI::kMaxPayloadLength + 1);
  const char* error = nullptr;
  CHECK(!MISSASI::ValidateMessage(message, &error));
  CHECK(error != nullptr);
}

void TestValidateMessageRejectsUnsupportedVersion() {
  MISSASI::VehicleMessage message;
  message.version = MISSASI::kProtocolVersion + 1;
  const char* error = nullptr;
  CHECK(!MISSASI::ValidateMessage(message, &error));
}

void TestSequenceTrackerAcceptsMonotonicSequence() {
  MISSASI::SequenceTracker tracker;
  CHECK(tracker.Accept(10));
  CHECK(tracker.Accept(11));
  CHECK(tracker.Accept(500));
}

void TestSequenceTrackerRejectsDuplicateAndStale() {
  MISSASI::SequenceTracker tracker;
  CHECK(tracker.Accept(10));
  CHECK(!tracker.Accept(10));  // Duplicate.
  CHECK(!tracker.Accept(5));   // Stale.
  CHECK(tracker.Accept(20));
}

void TestSequenceTrackerAcceptsWraparound() {
  MISSASI::SequenceTracker tracker;
  CHECK(tracker.Accept(0xFFFE));
  CHECK(tracker.Accept(0xFFFF));
  CHECK(tracker.Accept(0));  // Natural 16-bit wraparound.
  CHECK(tracker.Accept(1));
}

}  // namespace

int main() {
  TestEncodeDecodeRoundTrip();
  TestDecoderHandlesFragmentedReads();
  TestDecoderRejectsBadCrc();
  TestDecoderResynchronizesAfterGarbage();
  TestDecoderRejectsOversizedPayloadLength();
  TestValidateMessageRejectsOversizedPayload();
  TestValidateMessageRejectsUnsupportedVersion();
  TestSequenceTrackerAcceptsMonotonicSequence();
  TestSequenceTrackerRejectsDuplicateAndStale();
  TestSequenceTrackerAcceptsWraparound();

  if (g_failures == 0) {
    std::printf("test_protocol: all checks passed\n");
    return 0;
  }
  std::fprintf(stderr, "test_protocol: %d check(s) failed\n", g_failures);
  return 1;
}
