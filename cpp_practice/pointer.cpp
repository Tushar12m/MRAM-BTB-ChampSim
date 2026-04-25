#include <iostream>
using namespace std;

int main(){

    int a = 19;
    std::string b = "Tushar";

    cout << "this is the address or pointer to a : "<< &a << endl; // WAY TO PRINT THE ADDRESS OF A VARIABLE
    cout << "this is the address or pointer to b : "<< &b << endl;

    int *pA = &a; // way to create a pointer varaible and assign the address of a to it

    cout << *pA << endl; // way to print the value of a usign pointer variable pA

    std::string name = "Tushar";
    string *pName = &name; // way to create a pointer varaible and assign the address of name to it

    cout << *pName << endl; // way to print the value of name usign pointer variable pName
    

    return 0;
    



}