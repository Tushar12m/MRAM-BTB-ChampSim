#include <iostream>

int main(){
    std::string name ="ChampSim";
    int num = 3;
    double v = 3.14;
    char g = 'A';

    std::cout<< "name of simulator is " << name << std::endl;
    std::cout<< "version is "<< v << " but it was supposed to be " << num << std::endl;
    std::cout << "this is a char " << g << std::endl;

    v = 3.19;

    std:: cout << "we are going to buy " << v << std::endl;

    return 0;
}