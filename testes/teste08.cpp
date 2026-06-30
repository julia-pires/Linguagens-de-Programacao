#include <iostream>

int main() {
    int a;
    a = 20;
    {
        int a;
        a = 10;
        std::cout << a;
        {
            int a;
            a = 5;
            std::cout << a;
        }
    } 
    std::cout << a;
}