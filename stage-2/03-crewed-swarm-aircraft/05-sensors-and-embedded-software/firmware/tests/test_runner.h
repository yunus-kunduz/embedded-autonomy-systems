#ifndef TEST_RUNNER_H
#define TEST_RUNNER_H

#include <stdio.h>

extern unsigned g_checks;
extern unsigned g_failures;

#define CHECK(condition)                                                       \
    do {                                                                       \
        g_checks++;                                                            \
        if (!(condition)) {                                                    \
            g_failures++;                                                      \
            (void)printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #condition);    \
        }                                                                      \
    } while (0)

#define CHECK_EQ(actual, expected)                                             \
    do {                                                                       \
        g_checks++;                                                            \
        if ((actual) != (expected)) {                                           \
            g_failures++;                                                      \
            (void)printf(                                                      \
                "FAIL %s:%d %s == %s\n", __FILE__, __LINE__, #actual, #expected \
            );                                                                 \
        }                                                                      \
    } while (0)

#define RUN_TEST(fn)                                                           \
    do {                                                                       \
        unsigned before = g_failures;                                          \
        fn();                                                                  \
        (void)printf("TEST %s %s\n", #fn, (g_failures == before) ? "PASS" : "FAIL"); \
    } while (0)

#endif /* TEST_RUNNER_H */
