#include <iostream>

int main(){

    int a,b,c;
    std::cout << "entre base";
    std::cin >> a;
    std::cout << "entre exponent";
    std::cin >> b;
    c = 1;
    for(int  i = 0; i < b ; i++){
        c = c*a;

    }
    std::cout << "result is " << c << std::endl;
}