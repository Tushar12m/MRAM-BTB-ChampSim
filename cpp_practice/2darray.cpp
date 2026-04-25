#include <iostream>

int main(){
    int array[3][3] = {
        {1,2,3},
        {4,5,6},
        {7,8,9}
    };

    std::cout << array[1][1] << std::endl;

    for(int i = 0; i < 3; i++){
        for(int j = 0; j < 3; j++){
            std::cout << array[i][j]<< " ";
        }
        std::cout << std::endl;
    }
    return 0;
}