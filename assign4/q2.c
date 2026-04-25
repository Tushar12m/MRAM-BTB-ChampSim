#include <stdio.h>
#include <pthread.h>
#include <fcntl.h>
#include <unistd.h>
#include <string.h>
#include <semaphore.h>

sem_t file_ready;  // Semaphore so T2 waits until T1 creates the file

// T1: Creates the file data.txt
void *create_file(void *arg) {
    int fd = open("data.txt", O_CREAT | O_WRONLY | O_TRUNC, 0644);
    if (fd < 0) {
        perror("T1: open failed");
        sem_post(&file_ready);
        return NULL;
    }
    close(fd);
    printf("T1: File 'data.txt' created successfully.\n");
    sem_post(&file_ready);  // Signal T2 that file is ready
    return NULL;
}

// T2: Writes content to data.txt
void *write_file(void *arg) {
    sem_wait(&file_ready);  // Wait until T1 creates the file

    int fd = open("data.txt", O_WRONLY | O_APPEND);
    if (fd < 0) {
        perror("T2: open failed");
        return NULL;
    }

    const char *content = "Hello from Thread T2!\nThis content was written by T2 into data.txt\n";
    write(fd, content, strlen(content));
    close(fd);
    printf("T2: Content written to 'data.txt' successfully.\n");
    return NULL;
}

int main() {
    pthread_t t1, t2;
    sem_init(&file_ready, 0, 0);

    pthread_create(&t1, NULL, create_file, NULL);
    pthread_create(&t2, NULL, write_file, NULL);

    pthread_join(t1, NULL);
    pthread_join(t2, NULL);

    sem_destroy(&file_ready);

    // Show what was written
    printf("\nContents of data.txt:\n");
    system("cat data.txt");

    return 0;
}

