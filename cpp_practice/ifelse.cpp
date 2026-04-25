#include <iostream>

int main() {
    char g;
    double h;

    std::cout << "What is your gender?? (M/F)" << std::endl;
    std::cin >> g;

    std::cout << "What is your height?? (in ft): ";
    std::cin >> h;

    // Use single quotes for char literals: 'M' instead of M
    if ((g == 'M' || g == 'm') && h >= 6) {
        std::cout << "You're a tall man" << std::endl;
    } 
    else if ((g == 'F' || g == 'f') && h >= 5.5) {
        std::cout << "You're a tall female" << std::endl;
    } 
    else if ((g == 'M' || g == 'm') && h < 6) {
        std::cout << "You are not a tall man" << std::endl;
    } 
    else if ((g == 'F' || g == 'f') && h < 5.5) {
        // Removed the stray '4' that was at the end of this line
        std::cout << "You are not a tall female" << std::endl;
    }

    return 0;
}