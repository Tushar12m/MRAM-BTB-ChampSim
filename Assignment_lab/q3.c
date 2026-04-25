
#include<stdio.h>
#include<stdlib.h>
#include<unistd.h>

int main()
{
int n,m ;
printf(" entre a n for factorial: ");
scanf("%d", &n);
printf("enter a m for fibonaci: ");
scanf("%d", &m);

pid_t pid = fork();

if(pid == 0){

sleep(1);

printf(" I am child and my pid and parents pid is %d and %d", getpid(), getppid());

long long t1 = 0 , t2 = 1, next_term;
for(int i = 1; i <= m; ++i)
{
if ( i == m)
{printf("%lld.\n", t1);}
else
{printf("%lld,", t1);}

next_term = t1+t2;
t1 = t2;
t2= next_term;}

}
else 
{
long long fact= 1;
for (int  i = 1; i <= n ; ++i){
fact *= i;}
printf(" factorial is %lld\n", fact);

exit(0);}
return 0;
}

