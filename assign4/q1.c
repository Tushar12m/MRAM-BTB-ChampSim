#include <stdio.h>
#include <pthread.h>
#include <stdlib.h>

// Structure to pass two numbers and get result back
typedef struct {
    int a;
    int b;
    int result;
} Args;

// Thread function: computes sum
void *sum_thread(void *arg) {
    Args *args = (Args *)arg;
    args->result = args->a + args->b;
    printf("T1: Computed sum of %d + %d = %d\n", args->a, args->b, args->result);
    return NULL;
}

int main() {
    pthread_t t1;
    Args args;

    // Main passes two numbers
    args.a = 45;
    args.b = 55;
    args.result = 0;

    printf("Main: Passing numbers %d and %d to T1\n", args.a, args.b);

    pthread_create(&t1, NULL, sum_thread, &args);
    pthread_join(t1, NULL);   // Wait for T1 to finish

    // Main prints the result returned by T1
    printf("Main: Sum returned by T1 = %d\n", args.result);
    return 0;
}
