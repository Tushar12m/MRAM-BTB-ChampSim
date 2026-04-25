#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/ipc.h>
#include <sys/shm.h>
#include <sys/sem.h>
#include <sys/wait.h>

#define BUFFER_SIZE 20

// Semaphore set indices
#define MUTEX 0   // mutual exclusion for buffer
#define EMPTY 1   // counts empty slots (init = 20)
#define FULL  2   // counts filled slots (init = 0)

typedef struct {
    int buffer[BUFFER_SIZE];
    int in;               // next write position
    int out;              // next read position
    long SUM;             // accumulated sum by consumers
    int total_consumed;   // how many items consumed so far
    int total_to_consume; // = m * 100
} SharedData;

void sem_wait_op(int semid, int semnum) {
    struct sembuf op = {semnum, -1, 0};
    semop(semid, &op, 1);
}

void sem_post_op(int semid, int semnum) {
    struct sembuf op = {semnum, 1, 0};
    semop(semid, &op, 1);
}

void producer(SharedData *shared, int semid, int id) {
    for (int i = 1; i <= 100; i++) {
        sem_wait_op(semid, EMPTY);      // wait for empty slot
        sem_wait_op(semid, MUTEX);      // enter critical section

        shared->buffer[shared->in] = i;
        shared->in = (shared->in + 1) % BUFFER_SIZE;
        printf("Producer %d: wrote %d\n", id, i);

        sem_post_op(semid, MUTEX);      // exit critical section
        sem_post_op(semid, FULL);       // signal item available
    }
    printf("Producer %d: FINISHED all 100 items.\n", id);
}

void consumer(SharedData *shared, int semid, int id) {
    while (1) {
        sem_wait_op(semid, FULL);       // wait for an item
        sem_wait_op(semid, MUTEX);      // enter critical section

        // Check if all items already consumed
        if (shared->total_consumed >= shared->total_to_consume) {
            sem_post_op(semid, MUTEX);
            break;
        }

        int val = shared->buffer[shared->out];
        shared->out = (shared->out + 1) % BUFFER_SIZE;
        shared->total_consumed++;
        shared->SUM += val;
        printf("Consumer %d: read %d | SUM so far = %ld\n", id, val, shared->SUM);

        sem_post_op(semid, MUTEX);      // exit critical section
        sem_post_op(semid, EMPTY);      // signal empty slot
    }
    printf("Consumer %d: FINISHED.\n", id);
}

int main() {
    int m, n;
    printf("Enter number of producers (m): ");
    scanf("%d", &m);
    printf("Enter number of consumers (n): ");
    scanf("%d", &n);

    // Create shared memory
    int shmid = shmget(IPC_PRIVATE, sizeof(SharedData), IPC_CREAT | 0666);
    if (shmid < 0) { perror("shmget"); exit(1); }

    SharedData *shared = (SharedData *)shmat(shmid, NULL, 0);
    shared->in = 0;
    shared->out = 0;
    shared->SUM = 0;
    shared->total_consumed = 0;
    shared->total_to_consume = m * 100;

    // Create semaphore set with 3 semaphores
    int semid = semget(IPC_PRIVATE, 3, IPC_CREAT | 0666);
    if (semid < 0) { perror("semget"); exit(1); }
    semctl(semid, MUTEX, SETVAL, 1);            // mutex = 1
    semctl(semid, EMPTY, SETVAL, BUFFER_SIZE);  // empty slots = 20
    semctl(semid, FULL,  SETVAL, 0);            // full slots = 0

    // Store PIDs to wait for producers and consumers separately
    pid_t *prod_pids = malloc(m * sizeof(pid_t));
    pid_t *cons_pids = malloc(n * sizeof(pid_t));

    // Fork m producers
    for (int i = 0; i < m; i++) {
        prod_pids[i] = fork();
        if (prod_pids[i] == 0) {
            producer(shared, semid, i + 1);
            shmdt(shared);
            exit(0);
        }
    }

    // Fork n consumers
    for (int i = 0; i < n; i++) {
        cons_pids[i] = fork();
        if (cons_pids[i] == 0) {
            consumer(shared, semid, i + 1);
            shmdt(shared);
            exit(0);
        }
    }

    // Wait for ALL producers to finish first
    for (int i = 0; i < m; i++) waitpid(prod_pids[i], NULL, 0);
    printf("Parent: All producers finished.\n");

    // Wake up any consumers blocked on sem_wait(FULL)
    for (int i = 0; i < n; i++) sem_post_op(semid, FULL);

    // Wait for ALL consumers to finish
    for (int i = 0; i < n; i++) waitpid(cons_pids[i], NULL, 0);
    printf("Parent: All consumers finished.\n");

    printf("\n========================================\n");
    printf("Final SUM        = %ld\n", shared->SUM);
    printf("Expected SUM     = %ld  (m=%d x 5050)\n", (long)m * 5050, m);
    printf("========================================\n");

    shmdt(shared);
    shmctl(shmid, IPC_RMID, NULL);
    semctl(semid, 0, IPC_RMID);
    free(prod_pids);
    free(cons_pids);
    return 0;
}

