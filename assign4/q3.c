#include <stdio.h>
#include <pthread.h>
#include <stdlib.h>
#include <unistd.h>

#define SIZE 10000

int arr1[SIZE];
int arr2[SIZE];

// Thread function: for each element, prints (element + 2) * 4
void *process_array(void *arg) {
    int *arr = (int *)arg;

    pthread_setcancelstate(PTHREAD_CANCEL_ENABLE, NULL);
    pthread_setcanceltype(PTHREAD_CANCEL_DEFERRED, NULL);

    for (int i = 0; i < SIZE; i++) {
        pthread_testcancel();  // Check if main has requested cancellation
        int val = (arr[i] + 2) * 4;
        printf("%d ", val);
        fflush(stdout);
    }
    printf("\n[Thread finished all elements]\n");
    return NULL;
}

int main() {
    pthread_t t1, t2;

    // Initialize arrays
    for (int i = 0; i < SIZE; i++) {
        arr1[i] = i;
        arr2[i] = i;
    }

    printf("Main: Spawning T1 and T2...\n");
    pthread_create(&t1, NULL, process_array, arr1);
    pthread_create(&t2, NULL, process_array, arr2);

    sleep(1);  // Wait 1 second

    printf("\nMain: 1 second passed. Canceling T1 and T2...\n");
    pthread_cancel(t1);
    pthread_cancel(t2);

    pthread_join(t1, NULL);
    pthread_join(t2, NULL);

    printf("Main: Both threads canceled successfully.\n");
    return 0;
}
