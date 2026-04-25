#include <iostream>

int main() {

    double a, b, c;
    std::string name;
    std ::cout << "Entre your name: ";
    getline(std::cin,name );

    std::cout << "entre three numbers ";
    std::cin>> a>>b>>c;

    std::cout<< "Hello "<< name  << " this is your Calculator" <<std::endl;

    std::cout << "the sum of the three numbers is: " << a + b + c << std::endl;
    std::cout << "the product of the three numbers is: " << a * b * c << std::endl;
    std::cout << "the average of the three numbers is: " << (a + b + c) / 3.0 << std::endl; 

    return 0;

}