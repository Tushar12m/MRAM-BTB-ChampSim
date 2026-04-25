#include <iostream>
class Chef{
    public:
        std::string makechicken(){
        return "making chicken";

    }
    std::string makesalad(){
        return "making salad";

    }
    std::string makeSpecialDish(){
        return "making special dish";
    }   
};

class indianchef : public Chef{
    public:
    std::string makebiryani(){
        return "chef makes biryani";}
    std::string makespecialDish(){
        return "making special dish: PURANPOLI";
    }
};
int main(){
    Chef chef;
    std::cout << chef.makechicken() << std::endl;
    std::cout << chef.makesalad() << std::endl;  
    std::cout<< chef.makeSpecialDish();

    indianchef indianchef;
    std::cout<< indianchef.makechicken() << std::endl   ;
    std::cout<< indianchef.makebiryani() << std::endl;
    std::cout<< indianchef.makeSpecialDish() << std::endl;

    return 0;

}