#include <iostream>

int volume(int a,int b,int c){
    return a*b*c;
}

int surfacearea(int a, int b, int c){
    return 2*(a*b + b*c + a*c);
}

int main(){
    int a,b,c;

    std::cout << "Enter length, breadth and height: ";
    std::cin>> a >> b >>c;

    std::cout<< "Volume is " << volume(a,b,c) << std::endl;
    std::cout<< "Surface area is " << surfacearea(a,b,c) << std::endl;

    return 0;
}