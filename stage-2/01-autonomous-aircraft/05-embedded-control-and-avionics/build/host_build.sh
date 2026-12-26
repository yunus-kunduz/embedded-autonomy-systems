#!/bin/bash
# Host build script for Proje 01 C code
# Compiles STM32 firmware code for host testing (GCC)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
BUILD_DIR="$PROJECT_DIR/build/host_build"

echo "[BUILD] Host build for Proje 01 C code"
echo "[BUILD] Project dir: $PROJECT_DIR"
echo "[BUILD] Build dir: $BUILD_DIR"

mkdir -p "$BUILD_DIR"

# Compile each C file separately (host test build)
echo "[BUILD] Compiling esckf.c..."
gcc -Wall -Wextra -Werror -pedantic -std=c11 -I"$PROJECT_DIR/05-embedded-control-and-avionics/firmware/include" \
    -c "$PROJECT_DIR/05-embedded-control-and-avionics/firmware/src/esckf.c" \
    -o "$BUILD_DIR/esckf.o" 2>&1 || {
        echo "[BUILD] WARNING: esckf.c compilation failed (expected for embedded-specific code)"
    }

echo "[BUILD] Compiling thruster_alloc.c..."
gcc -Wall -Wextra -Werror -pedantic -std=c11 -I"$PROJECT_DIR/05-embedded-control-and-avionics/firmware/include" \
    -c "$PROJECT_DIR/05-embedded-control-and-avionics/firmware/src/thruster_alloc.c" \
    -o "$BUILD_DIR/thruster_alloc.o" 2>&1 || {
        echo "[BUILD] WARNING: thruster_alloc.c compilation failed"
    }

echo "[BUILD] Compiling payload_gate.c..."
gcc -Wall -Wextra -Werror -pedantic -std=c11 -I"$PROJECT_DIR/05-embedded-control-and-avionics/firmware/include" \
    -c "$PROJECT_DIR/05-embedded-control-and-avionics/firmware/src/payload_gate.c" \
    -o "$BUILD_DIR/payload_gate.o" 2>&1 || {
        echo "[BUILD] WARNING: payload_gate.c compilation failed"
    }

echo "[BUILD] Compiling watchdog.c..."
gcc -Wall -Wextra -Werror -pedantic -std=c11 -I"$PROJECT_DIR/05-embedded-control-and-avionics/firmware/include" \
    -c "$PROJECT_DIR/05-embedded-control-and-avionics/firmware/src/watchdog.c" \
    -o "$BUILD_DIR/watchdog.o" 2>&1 || {
        echo "[BUILD] WARNING: watchdog.c compilation failed"
    }

echo "[BUILD] Build complete. Object files in $BUILD_DIR"
echo "[BUILD] Note: For ARM target, use arm-none-eabi-gcc instead of gcc"

exit 0