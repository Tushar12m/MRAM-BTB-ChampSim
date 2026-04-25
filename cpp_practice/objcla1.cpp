#include <iostream>

class Book{        // Creating a c class, CLASS IS A BLUEPRINT OR TEMPLATE FOR CREATING OBJECTS
    public:   // PUBLIC IS AN ACCESS SPECIFIER, IT ALLOWS THE MEMBERS OF THE CLASS TO BE ACCESSED FROM OUTSIDE THE CLASS
        std::string title; // THIS ARE ATTRIBUTES OR PROPERTIES OF THE CLASS
        std::string author;
        int pages;
};

int main(){

    Book book1; // CREATING A N OJECT, WHICH IS AN INSTANCE OF THE CLASS, BOOK1 IS AN OBJECT OF THE CLASS BOOK
    book1.title = "Shinchan";
    book1.author = "Yoshito Usui";
    book1.pages = 289;

    std::cout << book1.title << std::endl;

    Book book2;
    book2.title = "Doraemon";
    book2.author = "Fujiko F. Fujio";
    book2.pages = 200;

    std::cout << book2.title << std::endl;  
COD
}