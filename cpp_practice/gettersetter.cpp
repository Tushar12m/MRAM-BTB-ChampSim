#include <iostream>

class Movie{
    private:
        std::string rating;
    public:
        std::string name;
        std::string director;
        Movie(std::string aName, std::string aDirector, std::string aRating){
            name = aName;
            director = aDirector;
            rating = aRating;};
        void setrating(std::string aRating){
            if(aRating == "G" || aRating == "PG" || aRating == "PG-13" || aRating == "R" || aRating == "NR"){
                rating = aRating;
            }
            else{
                rating = "NR";
        }};
        void getrating(){
            std::cout << name << " has a rating of " << rating << std::endl;
        }
        
};

int main(){

        Movie avengers("The Avengers", "Joss Whedon", "PG-13");
        avengers.getrating();
        avengers.setrating("dog");
        avengers.getrating();
    
        return 0;
}