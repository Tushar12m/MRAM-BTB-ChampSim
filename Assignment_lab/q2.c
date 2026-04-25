#include<stdio.h>
#include<unistd.h>
#include<sys/wait.h>
#include<stdlib.h>

int main(){

printf(" I am p , my pid is %d  and my parents pis is %d\n", getpid(), getppid());

pid_t pid_q = fork();

if (pid_q == 0)
{
printf(" i am q , my pid is %d and parents pid is %d\n", getpid(), getppid());

pid_t pid_s = fork();

if(pid_s == 0)
{
printf(" i am s, my pid and parents pid is %d and %d\n", getpid(), getppid());
exit(0);
}
else
{
pid_t pid_T = fork();

if( pid_T == 0)
{
printf(" iam  t , my pid is %d and parents pid is %d\n", getpid(), getppid());
exit(0);}
else
{
wait(NULL);
wait(NULL);
exit(0);}}}

else
{
pid_t pid_r = fork();

if(pid_r == 0){
printf(" iam r, my pid is %d and parents pid is %d\n", getpid(), getppid());

pid_t pid_u = fork();

if(pid_u == 0){
printf(" ima u, my pid is %d and parents pid is %d\n", getpid(), getppid());
exit(0);}
else
{wait(NULL);
exit(0);}
}
wait(NULL);
wait(NULL);

return 0;
}
