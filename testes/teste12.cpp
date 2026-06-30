#include <iostream>

void exibir(int a, int b) {
    std::cout << a;
    std::cout << b;
}

int dobrar(int a) {
    int resultado;
    resultado = a;
    return resultado;
}

int main() {
    int x;
    int y;
    int a;
    x = 10;
    y = 20;

    exibir(x, y);
    a = dobrar(x);

    {
        int z;
        z = 5;
        std::cout << z;
        
        {
            int z;
            z = 15;
            std::cout << z;
            
        }

    }

    std::cout << x;
    std::cout << a;
}