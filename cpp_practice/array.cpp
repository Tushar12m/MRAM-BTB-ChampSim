#include <iostream>

int main() {
    // 1. Initialization: array is {3, 7, 5, 0, 0}
    int array[5] = {3, 7, 5};

    // 2. Modify elements
    array[2] = 12; // Changes 5 to 12
    array[4] = 1;  // Changes the last 0 to 1

    // 3. Clean Loop for Output
    std::cout << "Final Array: ";
    for (int i = 0; i < 5; i++) {
        std::cout << array[i];
        
        // Add comma only between elements, not at the end
        if (i < 4) {
            std::cout << ", ";
        }
    }
    std::cout << std::endl;

    return 0;
}