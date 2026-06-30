# Analisador e Interpretador de C++

Alunas: Eduarda Barragan e Julia Pires.

## 1. Como rodar?

Primeiro, execute o analisador para gerar o arquivo `.bytecode`:

```bash
python analisador.py testes/teste12.cpp
```

Depois, execute o interpretador usando o arquivo `.bytecode` gerado:

```bash
python interpretador.py testes/teste12.bytecode
```

Exemplo de saída:

```bash
10205151010
```

Também é possível executar outros testes com o analisador:

```bash
python analisador.py testes/teste01.cpp
python analisador.py testes/erros/erro01.cpp
python analisador.py testes/advertencia01.cpp
```

-----------------------------

## 2. Testes de sintaxe válida

Cada arquivo demonstra um aspecto da sintaxe aceita, sem erros semânticos.
___________________________________________________________________
teste01.cpp   | Definição de função               
teste02.cpp   | Declaração e atribuição de variável inteira             
teste03.cpp   | Saída com std::cout                                     
teste04.cpp   | Chamada de função sem parâmetros                        
teste05.cpp   | Variável declarada e usada dentro da função                    
teste06.cpp   | Função int com return ignorado, sendo chamadas como statement                     
teste07.cpp   | Redeclarar variável em um escopo interno (bloco)
teste08.cpp   | Redeclarar variável com bloco dentro de bloco
teste09.cpp   | Função com parâmetros            
teste10.cpp   | Função que recebe parâmetros inteiros e os utiliza           
teste11.cpp   | Atribuição de função com retorno inteiro para variável
teste12.cpp   | Tudo junto em um programa completo
__________________________________________________________________

-----------------------------

## 3. Erros semânticos detectados

erro01.cpp - Variável usada sem declarar                      
        erro01.cpp: In function ‘int main()’:
        erro01.cpp:4:5: error: ‘a’ was not declared in this scope
                |     a = 10;                     
___________________________________________________________________

erro02.cpp - Variável declarada duas vezes no mesmo escopo    
        erro02.cpp: In function ‘int main()’:
        erro02.cpp:5:9: error: redeclaration of ‘int a’
                |     int a;
                |         ^
        erro02.cpp:4:9: note: ‘int a’ previously declared here
                |     int a;
___________________________________________________________________

erro03.cpp - Variável de escopo interno acessada externamente 
        erro03.cpp: In function ‘int main()’:
        erro03.cpp:10:5: error: ‘a’ was not declared in this scope
                |     a = 20;
                |     ^    
___________________________________________________________________

erro04.cpp - Variável não declarada em std::cout              
        erro04.cpp: In function ‘int main()’:
        erro04.cpp:4:18: error: ‘a’ was not declared in this scope
                |     std::cout << a;    
___________________________________________________________________

erro05.cpp - Função definida duplamente definida                       
        erro05.cpp:6:6: error: redefinition of ‘void mostrarValor()’
                | void mostrarValor() {
                |      ^~~~~~~~~~~~
        erro05.cpp:3:6: note: ‘void mostrarValor()’ previously defined here
                | void mostrarValor() {
___________________________________________________________________

erro06.cpp - Chamada de função desconhecida                   
        erro06.cpp: In function ‘int main()’:
        erro06.cpp:2:5: error: ‘novaFuncao’ was not declared in this scope
                |     novaFuncao();
___________________________________________________________________

erro07.cpp - return com valor em função void  
        erro07.cpp: In function ‘void novaFuncao()’:
        erro07.cpp:2:12: error: return-statement with a value, in function returning ‘void’ [-fpermissive]
                |     return 10;
___________________________________________________________________

erro08.cpp - Ausência da função main        
        /usr/bin/ld: /usr/lib/gcc/x86_64-linux-gnu/13/../../../x86_64-linux-gnu/Scrt1.o: in function `_start':
        (.text+0x1b): undefined reference to `main'
        collect2: error: ld returned 1 exit status
___________________________________________________________________

erro09.cpp - Função void no lado direito da atribuição 
        erro09.cpp: In function ‘int main()’:
        erro09.cpp:6:19: error: void value not ignored as it ought to be
          |     a = novaFuncao();
___________________________________________________________________

-----------------------------

## 4. Advertências
___________________________________________________________________
| advertencia01.cpp | Variável declarada mas nunca utilizada                    
| advertencia02.cpp | Shadowing: variável interna tem mesmo nome que a externa
___________________________________________________________________

-----------------------------

## 5. Subconjunto aceito pelo Analisador e Interpretador

- #include <iostream>
- Função main
- Definição de funções `void` ou `int`, com ou sem parâmetros inteiros
- Declaração de variável -> int a;
- Atribuição de inteiro, variável ou função com retorno int -> a = 10; | a = b; | a = f() (com f do retorno do int)
- Saída: std::cout << a;
- Chamada de função -> f(); | f(x, y); | f(3, 5);
- Retorno com valor inteiro -> return a;
- Blocos internos `{ }` com escopo próprio


## 6. Interpretador

O interpretador executa o arquivo `.bytecode` gerado pelo analisador.

Ele reconhece instruções como:

- `fun nomeFuncao()`
- `set escopo:variavel valor`
- `out escopo:variavel`
- `out_lit valor`
- `sub nomeFuncao()`
- `ret_val valor`
- `ret`

A execução começa pela função `main()`.

As instruções de saída imprimem diretamente no terminal, simulando o comportamento de `std::cout` no código C++ analisado.

## 7. Limitações conhecidas
- Funções do tipo `int` sem `return` não são verificadas pelo analisador.
  Em C++ real isso causa comportamento indefinido em tempo de execução.

- O interpretador executa apenas o bytecode gerado pelo analisador deste projeto.

- A saída é impressa diretamente no terminal, sem adicionar quebras de linha automaticamente.
