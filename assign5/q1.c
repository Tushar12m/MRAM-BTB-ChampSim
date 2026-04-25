#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/ipc.h>
#include <sys/shm.h>
#include <sys/wait.h>

int main() {
    // Create shared memory for X
    int shmid = shmget(IPC_PRIVATE, sizeof(int), IPC_CREAT | 0666);
    if (shmid < 0) { perror("shmget"); exit(1); }

    int *X = (int *)shmat(shmid, NULL, 0);
    *X = 0;
    printf("Parent: X initialized to %d\n", *X);

    pid_t c1 = fork();
    if (c1 == 0) {
        // Child C1: increment X by 2, 10 times (NO synchronization)
        for (int i = 0; i < 10; i++) {
            int temp = *X;       // read X
            usleep(10000);       // artificial delay — opens race condition window
            *X = temp + 2;       // write X back
            printf("C1: X = %d\n", *X);
        }
        shmdt(X);
        exit(0);
    }

    pid_t c2 = fork();
    if (c2 == 0) {
        // Child C2: decrement X by 2, 10 times (NO synchronization)
        for (int i = 0; i < 10; i++) {
            int temp = *X;       // read X
            usleep(10000);       // artificial delay — opens race condition window
            *X = temp - 2;       // write X back
            printf("C2: X = %d\n", *X);
        }
        shmdt(X);
        exit(0);
    }

    waitpid(c1, NULL, 0);
    waitpid(c2, NULL, 0);

    printf("Parent: Final value of X = %d\n", *X);
    printf("(Expected 0 ideally, but race condition may cause non-zero result)\n");

    shmdt(X);
    shmctl(shmid, IPC_RMID, NULL);
    return 0;
}
