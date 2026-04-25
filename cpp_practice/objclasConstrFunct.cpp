#include <iostream>

class Book{
    public:
    std::string title;
    std::string author;
    int pages;

    Book(){  // This is a constructor function called when you create an object and dont pass the paramater values to it
        title = "No title";
        author = "no author";
        pages= 0;
    }

    Book(std::string aTitle, std::string aAuthor, int aPages ){ // Constructor function called when you create and pass the paramters there values
        title = aTitle;
        author = aAuthor;
        pages = aPages;
    }
};

int main(){

    Book book1("Shinchan" , "Yoshito Usui", 289); // CREATING A N OJECT, WHICH IS AN INSTANCE OF THE CLASS, BOOK1 IS AN OBJECT OF THE CLASS BOOK
    std::cout << book1.title << std::endl;
    Book book2("Doraemon", "Fujiko F. Fujio", 200);
    std::cout << book2.title << std::endl;

    Book book3;

    std::cout << book3.title << std::endl;

    return 0;
    

}