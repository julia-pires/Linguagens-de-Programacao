import sys

def carregarBytecode(caminhoArquivo):
    funcoes = {}
    funcaoAtual = None

    with open(caminhoArquivo, "r", encoding="utf-8") as arquivo:
        for numeroLinha, linhaOriginal in enumerate(arquivo, start=1):
            linha = linhaOriginal.strip()

            if not linha:
                continue

            if linha.startswith("fun "):
                funcaoAtual = linha.split(maxsplit=1)[1]

                if funcaoAtual in funcoes:
                    raise RuntimeError(f"função redefinida no bytecode: {funcaoAtual}")

                funcoes[funcaoAtual] = []
                continue

            if funcaoAtual is None:
                raise RuntimeError(f"instrução fora de função na linha {numeroLinha}: {linha}")

            funcoes[funcaoAtual].append((numeroLinha, linha))

    return funcoes


class Interpretador:
    def __init__(self, funcoes):
        self.funcoes = funcoes
        self.memoria = {}
        self.pilhaChamadas = []

    def erro(self, mensagem):
        caminho = " -> ".join(self.pilhaChamadas) if self.pilhaChamadas else "início"
        raise RuntimeError(f"{mensagem} | pilha: {caminho}")

    def executar(self):
        if "main()" in self.funcoes:
            self.executarFuncao("main()")
        elif "global" in self.funcoes:
            self.executarFuncao("global")
        else:
            self.erro("função de entrada main() não encontrada")

    def executarFuncao(self, nomeFuncao):
        if nomeFuncao not in self.funcoes:
            self.erro(f"função não encontrada: {nomeFuncao}")

        self.pilhaChamadas.append(nomeFuncao)
        valorRetorno = None

        for numeroLinha, instrucao in self.funcoes[nomeFuncao]:
            partes = instrucao.split()

            if not partes:
                continue

            operacao = partes[0]

            if operacao == "set":
                if len(partes) != 3:
                    self.erro(f"instrução set inválida na linha {numeroLinha}: {instrucao}")

                destino = partes[1]
                origem = partes[2]
                self.memoria[destino] = self.obterValor(origem, nomeFuncao)

            elif operacao == "out":
                if len(partes) != 2:
                    self.erro(f"instrução out inválida na linha {numeroLinha}: {instrucao}")

                valor = self.obterValor(partes[1], nomeFuncao)
                print(valor, end="")

            elif operacao == "out_lit":
                if len(partes) != 2:
                    self.erro(f"instrução out_lit inválida na linha {numeroLinha}: {instrucao}")

                print(partes[1], end="")

            elif operacao == "sub":
                if len(partes) != 2:
                    self.erro(f"instrução sub inválida na linha {numeroLinha}: {instrucao}")

                self.executarFuncao(partes[1])

            elif operacao == "ret_val":
                if len(partes) != 2:
                    self.erro(f"instrução ret_val inválida na linha {numeroLinha}: {instrucao}")

                valorRetorno = self.obterValor(partes[1], nomeFuncao)
                self.pilhaChamadas.pop()
                return valorRetorno

            elif operacao == "ret":
                self.pilhaChamadas.pop()
                return valorRetorno

            else:
                self.erro(f"instrução desconhecida na linha {numeroLinha}: {instrucao}")

        self.pilhaChamadas.pop()
        return valorRetorno

    def obterValor(self, texto, funcaoAtual):
        if texto.isnumeric():
            return int(texto)

        if texto.endswith("()"):
            return self.executarFuncao(texto)

        if ":" in texto:
            if texto not in self.memoria:
                self.erro(f"variável não encontrada em tempo de execução: {texto}")
            return self.memoria[texto]

        nomeComEscopoAtual = f"{funcaoAtual}:{texto}"

        if nomeComEscopoAtual in self.memoria:
            return self.memoria[nomeComEscopoAtual]

        candidatos = [
            chave for chave in self.memoria
            if chave.endswith(f":{texto}") and chave.startswith(funcaoAtual)
        ]

        if len(candidatos) == 1:
            return self.memoria[candidatos[0]]

        self.erro(f"variável não encontrada em tempo de execução: {texto}")


def main():
    if len(sys.argv) != 2:
        print("Uso: python interpretador.py arquivo.bytecode")
        sys.exit(1)

    try:
        funcoes = carregarBytecode(sys.argv[1])
        interpretador = Interpretador(funcoes)
        interpretador.executar()
    except RuntimeError as erro:
        print(f"\nErro em tempo de execução: {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()