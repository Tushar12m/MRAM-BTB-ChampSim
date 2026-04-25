#include <iostream>
std::string dayname(int day){
    switch(day){
        case 1: return "Monday";
        case 2: return "tuesday";
        case 3: return "wednesday";
        case 4: return "thursday";
        case 5: return "friday"; 
        case 6: return "saturday";
        case 7: return "sunday";
        default: return "invalid day";
    };
}
int main(){
    int day;
    std::cout << "Enter the day number (1-7): ";
    std::cin >> day;

    std::string name = dayname(day);
    std::cout << "The day is: " << name << std::endl

    return 0;
}