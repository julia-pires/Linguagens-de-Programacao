import collections
import lark
import rich
import sys
import os

grammar = r"""
program: library?  function+ 
library: /#include/ "<" NAME ">" 
function: TYPE NAME "(" (TYPE NAME ("," TYPE NAME)*)? ")" "{" statement* "}" end
block: "{" statement* "}" end 
end:
?statement:  definition | attribution | block | function | call | return_ | output 
definition:  "int" NAME ";"
attribution: NAME "=" VALUE";" | NAME "=" call
call: NAME "(" (NAME | VALUE) ("," (NAME | VALUE))* ")" ";" | NAME "(" ")" ";"
return_: "return" VALUE  ";"
output: "std::cout" ("<<" (NAME | VALUE))+ ";"


TYPE: "void" | "int"  
NAME: /[A-Za-z_][A-Za-z0-9_]*/
NUMBER: /\d+/
VALUE: /\d+/ | /\w+/
%ignore /[ \t\n\r]+/
"""

# Le o arquivo passado como de teste, erro ou advertencia passado como argumento
program = open(sys.argv[1]).read()
parser = lark.Lark(grammar, start='program')

tree = parser.parse(program)


symbol_table = collections.ChainMap({'scope': 'global'})

#Para verificar se existe main
has_main = False

block_counter = 0

# Para advertencia de variaveis declaradas e nao utilizadas
declared_vars = []
used_vars = []

# Para verificar chamada de funcao no lado direito de atribuicao e funcao void como statement
in_attribution = False
current_var = None


bytecode = collections.defaultdict(list)

def emit(instruction):
    #procura funcao raiz
    func_scope = 'global'
    for m in symbol_table.maps:
        s = m.get('scope', '')
        if s and s != 'global' and '$b' not in s:
            func_scope = s
            break
    bytecode[func_scope].append(instruction)


def find_scope(NAME):
    #retorna o nome do escopo onde 'NAME' foi declarado.
    for m in symbol_table.maps:
        if NAME in m and NAME not in ('scope', 'type', '_parent'):
            return m.get('scope', 'global')
    return None


class Walker:

  def function(self, *vals):
    global has_main
    TYPE = vals[0]
    NAME = vals[1]
    if NAME == 'main':
        has_main = True
   
    if NAME in symbol_table:
        rich.print('[red]Error: redefined function', NAME)
        sys.exit(1)

    else:
        symbol_table[NAME] = TYPE

    # Coleta os nomes dos parâmetros em ordem
    param_names = []
    for i in range(2, len(vals), 2):
        param_tipo = vals[i]
        param_nome = vals[i+1]
        param_names.append(param_nome)

    # Guarda no escopo global junto com a função
    symbol_table.maps[-1][f'params:{NAME}'] = param_names

    symbol_table.maps.insert(0, {'scope': NAME+'()', 'type': TYPE})

    # parametros sao variaveis locais
    for i in range(2, len(vals), 2):
        param_tipo = vals[i]
        param_nome = vals[i+1]
        symbol_table.maps[0][param_nome] = param_tipo
        declared_vars.append(param_nome)

  def end(self):
    scope = symbol_table.maps[0].get('scope', '')
    if '$b' not in scope:
        emit('ret')
    symbol_table.maps.pop(0)

  def block(self):
    global block_counter
    block_counter += 1
    # descobre qual função pai está ativa
    parent_scope = 'global'
    for m in symbol_table.maps:
        s = m.get('scope', '')
        if s and s != 'block' and not '$b' in s:
            parent_scope = s
            break
    block_id = f'{parent_scope}$b{block_counter}'
    symbol_table.maps.insert(0, {'scope': block_id})

  def definition(self, NAME):
    if NAME not in symbol_table.maps[0]:
        symbol_table[NAME] = "int" # chainmap sem camada atual -> todos os escopos mais internos
        # se o nome já aparece ali, é shadowing
        declared_vars.append(NAME)
        # Verifica shadowing
        if NAME in symbol_table.parents:
            rich.print(f'[yellow]Warning: declaration of {NAME!r} shadows a previous declaration')
    else:
        rich.print('[red]Error: redefined variable', NAME)
        sys.exit(1)

  def attribution(self, NAME, *valores):
    global in_attribution, current_var
    
    if NAME not in symbol_table:
        rich.print(f'[red]Error: unknown variable {NAME}')
        sys.exit(1)

    used_vars.append(NAME)

    if not valores:
        #Se o lado direito e um call, sera tratado no call
        in_attribution = True
        current_var = NAME
        return
    
    VALUE = valores[0]

    if VALUE in symbol_table and symbol_table[VALUE] in ('void', 'int'):
        if symbol_table[VALUE] == 'void':
            rich.print(f'[red]Error: void value not ignored as it ought to be')
            sys.exit(1)

    if not VALUE.isnumeric() and VALUE not in symbol_table:
        rich.print(f'[red]Error: unknown variable {VALUE}')
        sys.exit(1)

    scope = find_scope(NAME)
    if scope is None or scope == 'block':
        scope = None
        for m in symbol_table.maps:
            s = m.get('scope', '')
            if s and s != 'block' and NAME in m:
                scope = s
                break
    if scope is None:
        scope = 'global'

    emit(f'set {scope}:{NAME} {VALUE}')

  def call(self, NAME, *params):
    global in_attribution, current_var

    if NAME not in symbol_table:
        rich.print(f'[red]Error: unknown function {NAME}')
        sys.exit(1)
    
    func_type = symbol_table[NAME]

    # Busca os nomes dos parâmetros formais da função chamada
    param_names = symbol_table.maps[-1].get(f'params:{NAME}', [])

    # Valida e emite set para cada argumento passado
    for i, arg in enumerate(params):
        if not arg.isnumeric() and arg not in symbol_table:
            rich.print(f'[red]Error: unknown variable {arg}')
            sys.exit(1)

        if i < len(param_names):
            param_nome = param_names[i]
            # O set vai para o escopo da função chamada (não do chamador)
            emit(f'set {NAME}():{param_nome} {arg}')

    # Emite o sub / set dependendo do contexto
    if in_attribution:
        if func_type == 'void':
            rich.print(f'[red]Error: void value not ignored as it ought to be')
            sys.exit(1)
        else:
            scope = None
            for m in symbol_table.maps:
                s = m.get('scope', '')
                if s and s != 'block' and current_var in m:
                    scope = s
                    break
            if scope is None:
                scope = 'global'
            emit(f'set {scope}:{current_var} {NAME}()')
        
        in_attribution = False
 
    #Verifica se funções com retorno são chamadas como statements
    else:
        if func_type == 'int':
            rich.print(f'[yellow]Warning: return value of function {NAME} ignored')
        emit(f'sub {NAME}()')
    

    for param in params:
        if not param.isnumeric() and param not in symbol_table:
            rich.print(f'[red]Error: unknown variable {param}')
            sys.exit(1)

  def return_(self, VALUE):
    func_type = symbol_table.maps[0].get('type')

    if func_type != 'int':
        rich.print('[red]Error: return statement with a value in function returning void')
        sys.exit(1)

    if not VALUE.isnumeric() and VALUE not in symbol_table:
            rich.print('[red]Error: unknown variable', VALUE)
            sys.exit(1)

    if not VALUE.isnumeric():
        used_vars.append(VALUE)
        scope = find_scope(VALUE)
        if scope is None or scope == "block":
            scope = symbol_table.maps[0].get("scope", "global")
        emit(f"ret_val {scope}:{VALUE}")

    else:
        emit(f"ret_val {VALUE}")
    
  def output(self, *vals):
     for var in vals:
            if not var.isnumeric() and var not in symbol_table:
                rich.print('[red]Error: unknown variable', var)
                sys.exit(1)
            elif not var.isnumeric():
              used_vars.append(var)
              scope = None
              for m in symbol_table.maps:
                s = m.get('scope', '')
                if s and s != 'block' and var in m:
                    scope = s
                    break
              if scope is None:
                scope = 'global'
              emit(f'out {scope}:{var}')
            else:
              emit(f'out_lit {var}')

        
  def visit(self, node):
    vals = [t.value for t in node.children if type(t) is lark.Token]
    if hasattr(self, node.data):
        getattr(self, node.data)(*vals)
    for child in node.children:
      if type(child) is lark.Tree:
        self.visit(child)

Walker().visit(tree)

if not has_main:
    rich.print('[red]Error: undefined reference to main')
    sys.exit(1)

for var in declared_vars:
    if var not in used_vars:
        rich.print('[yellow]warning: variable declared but never used', var)

nome_arq = os.path.splitext(sys.argv[1])[0]
bytecode_arq = nome_arq + '.bytecode'


with open(bytecode_arq, 'w') as f:
    for scope, instructions in bytecode.items():
        f.write(f'fun {scope}\n')
        for instr in instructions:
            f.write(f'  {instr}\n')
        f.write('\n')
 

#chama o interpretador automaticamente 

