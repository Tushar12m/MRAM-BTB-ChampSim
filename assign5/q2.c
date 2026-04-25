#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/ipc.h>
#include <sys/shm.h>
#include <sys/sem.h>
#include <sys/wait.h>

// Semaphore wait (P operation)
void sem_wait_op(int semid) {
    struct sembuf op = {0, -1, 0};
    semop(semid, &op, 1);
}

// Semaphore signal (V operation)
void sem_post_op(int semid) {
    struct sembuf op = {0, 1, 0};
    semop(semid, &op, 1);
}

int main() {
    // Create shared memory for X
    int shmid = shmget(IPC_PRIVATE, sizeof(int), IPC_CREAT | 0666);
    if (shmid < 0) { perror("shmget"); exit(1); }

    int *X = (int *)shmat(shmid, NULL, 0);
    *X = 0;

    // Create binary semaphore (mutex), initialized to 1
    int semid = semget(IPC_PRIVATE, 1, IPC_CREAT | 0666);
    if (semid < 0) { perror("semget"); exit(1); }
    semctl(semid, 0, SETVAL, 1);

    printf("Parent: X initialized to %d\n", *X);

    pid_t c1 = fork();
    if (c1 == 0) {
        // Child C1: increment X by 2, 10 times WITH semaphore protection
        for (int i = 0; i < 10; i++) {
            sem_wait_op(semid);      // ENTRY SECTION — acquire mutex
            int temp = *X;
            usleep(10000);           // delay inside critical section (safe now)
            *X = temp + 2;
            printf("C1: X = %d\n", *X);
            sem_post_op(semid);      // EXIT SECTION — release mutex
        }
        shmdt(X);
        exit(0);
    }

    pid_t c2 = fork();
    if (c2 == 0) {
        // Child C2: decrement X by 2, 10 times WITH semaphore protection
        for (int i = 0; i < 10; i++) {
            sem_wait_op(semid);      // ENTRY SECTION — acquire mutex
            int temp = *X;
            usleep(10000);           // delay inside critical section (safe now)
            *X = temp - 2;
            printf("C2: X = %d\n", *X);
            sem_post_op(semid);      // EXIT SECTION — release mutex
        }
        shmdt(X);
        exit(0);
    }

    waitpid(c1, NULL, 0);
    waitpid(c2, NULL, 0);

    printf("Parent: Final value of X = %d\n", *X);
    printf("(Should ALWAYS be 0 — semaphore prevents race condition)\n");

    shmdt(X);
    shmctl(shmid, IPC_RMID, NULL);
    semctl(semid, 0, IPC_RMID);
    return 0;
}

