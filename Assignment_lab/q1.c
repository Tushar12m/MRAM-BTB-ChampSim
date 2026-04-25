#include<stdio.h>
#include<sys/wait.h>
#include<unistd.h>

int main() {

pid_t pid =  fork();

if (pid < 0) {
fprintf(stderr, "fork invalid\n");
return 1;}
else if( pid == 0) {

printf("Hi! I am a child process. My PID is %d\n", getpid());
}
else {
wait(NULL);
printf("Hi! I am a parent process. My PID is %d", getpid());}
return 0;
}
