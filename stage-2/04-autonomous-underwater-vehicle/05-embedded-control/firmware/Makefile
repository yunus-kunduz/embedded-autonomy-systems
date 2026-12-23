CC ?= gcc
CFLAGS := -std=c11 -Wall -Wextra -Werror -pedantic -Iinclude
LDFLAGS := -lm
BUILD := build
TARGET := $(BUILD)/test_auv
SRC := src/depth_control.c src/thruster_alloc.c src/leak_safety.c src/payload_gate.c src/watchdog.c
TEST_SRC := tests/test_main.c

.PHONY: all test clean

all: $(TARGET)

$(TARGET): $(SRC) $(TEST_SRC) | $(BUILD)
	$(CC) $(CFLAGS) -fsanitize=undefined -fno-sanitize-recover=all -o $@ $(SRC) $(TEST_SRC) $(LDFLAGS)

$(BUILD):
	mkdir -p $(BUILD)

test: $(TARGET)
	./$(TARGET)

clean:
	rm -rf $(BUILD)
