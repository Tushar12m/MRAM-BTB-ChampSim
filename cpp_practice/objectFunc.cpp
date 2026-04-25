#include <iostream>

class Student{
    public:
        std::string name;
        std::string major;
        double gpa;
    Student(std::string aName, std::string aMajor, double aGpa){
        name = aName;
        major = aMajor;
        gpa = aGpa;
    }
    bool hashonors(){ // this is Object Function, each object whenever calls this uses ut own parameter in this function
        if(gpa >= 3.5){
            return true;
        }
        return false;
    }
};
int main(){
    Student student1("Tusha", "Computer Science", 3.8);
    Student student2("Sushant", "Mechanical Engineering", 3.2);

    std::cout << student1.name << " has honors: " << student1.hashonors() << std::endl;
    std::cout << student2.name << " has honors: " << student2.hashonors() << std::endl;

     return 0;
}