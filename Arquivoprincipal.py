import json
    # biblioteca para ler e salvar dicionários e listas em arquivos .JSON.
import os
    # biblioteca para trabalhar com arquivos e caminhos no sistema operacional.
import random
    # biblioteca para sortear o próximo desafio com base nas dificuldades.
import re
    # biblioteca para extrair o número da linha quando o código do aluno dá erro.
import subprocess
    # biblioteca para rodar a solução do aluno em um processo separado e capturar a saída.
import sys
    # biblioteca com informações do Python em execução (sys.executable).

PASTA_BASE = os.path.dirname(os.path.abspath(__file__))
    # garante que os arquivos sejam encontrados na mesma pasta do Arquivoprincipal.py,
    # mesmo que o programa seja executado a partir de outro diretório.
ARQUIVO_PERFIL = os.path.join(PASTA_BASE, "perfil.json")
    # caminho do arquivo que guarda o perfil e o progresso do aluno.
ARQUIVO_DESAFIOS = os.path.join(PASTA_BASE, "desafios.json")
    # caminho do arquivo que guarda o banco de exercícios.
ARQUIVO_RESPOSTA = os.path.join(PASTA_BASE, "resposta.py")
    # caminho do arquivo onde o aluno escreve a solução do desafio.
ARQUIVO_TEMPORARIO = os.path.join(PASTA_BASE, "execucao_temporaria.py")
    # arquivo temporário criado só para rodar a solução e apagado logo depois.

TEMPO_LIMITE = 5
    # segundos que a solução do aluno pode demorar em cada teste antes de considerar que travou.
MAX_LINHAS_MOSTRADAS = 10
    # quantas linhas de um texto grande aparecem na tela quando um teste falha.
AJUSTE_ACERTO = 0.1
    # quanto a dificuldade do tema diminui quando o aluno acerta.
AJUSTE_ERRO = 0.1
    # quanto a dificuldade do tema aumenta quando o aluno erra.
MAX_EXEMPLOS_VISIVEIS = 2
    # quantos exemplos aparecem na tela antes de testar com todos os casos do desafio.

MATERIAS_PROVA_1 = [
    "entrada/saida de dados",
    "variaveis, expressoes e instrucoes",
    "condicionais",
    "iteracao",
    "strings 1",
    "listas e tuplas 1",
]
# As provas têm matérias diferentes.

MATERIAS_PROVA_2 = [
    "entrada/saida de dados",
    "variaveis, expressoes e instrucoes",
    "condicionais",
    "iteracao",
    "strings 1",
    "strings 2",
    "listas e tuplas 1",
    "listas e tuplas 2",
    "funcoes",
    "dicionarios",
    "recursividade",
]


def salvar_perfil(perfil):
    # salva o dicionário com o perfil do aluno no arquivo JSON.
    with open(ARQUIVO_PERFIL, "w", encoding="utf-8") as arquivo:
        json.dump(perfil, arquivo, indent=4, ensure_ascii=False)


def carregar_perfil():
    # carrega o perfil do aluno (ou cria um novo se não existir / estiver corrompido).
    dificuldades_padrao = {
        "entrada/saida de dados": 0.5,
        "variaveis, expressoes e instrucoes": 0.5,
        "condicionais": 0.5,
        "iteracao": 0.5,
        "strings 1": 0.5,
        "strings 2": 0.5,
        "listas e tuplas 1": 0.5,
        "listas e tuplas 2": 0.5,
        "funcoes": 0.5,
        "dicionarios": 0.5,
        "recursividade": 0.5,
    }

    perfil = None
    if os.path.exists(ARQUIVO_PERFIL):
        try:
            with open(ARQUIVO_PERFIL, "r", encoding="utf-8") as arquivo:
                perfil = json.load(arquivo)
        except json.JSONDecodeError:
            print("perfil.json está corrompido. Criando um novo perfil.")
            perfil = None

    if not isinstance(perfil, dict):
        if perfil is not None:
            print("perfil.json está em formato inválido. Criando um novo perfil.")
        perfil = {}

    if not isinstance(perfil.get("dificuldade"), dict):
        perfil["dificuldade"] = {}
    if not isinstance(perfil.get("histórico"), list):
        perfil["histórico"] = []

    for tema, valor in dificuldades_padrao.items():
        atual = perfil["dificuldade"].get(tema)
        if not isinstance(atual, (int, float)) or isinstance(atual, bool):
            perfil["dificuldade"][tema] = valor
        else:
            perfil["dificuldade"][tema] = round(min(1.0, max(0.0, float(atual))), 2)

    salvar_perfil(perfil)
    return perfil


def carregar_desafios():
    # lê o banco de questões do arquivo desafios.json.
    try:
        with open(ARQUIVO_DESAFIOS, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
            if not isinstance(dados, list):
                print("Erro: desafios.json não contém uma lista de desafios válida.")
                return []
            return dados
    except FileNotFoundError:
        print(f"Erro: não encontrei o arquivo {os.path.basename(ARQUIVO_DESAFIOS)} em {PASTA_BASE}.")
        return []
    except json.JSONDecodeError:
        print(f"Erro: o arquivo {os.path.basename(ARQUIVO_DESAFIOS)} está corrompido.")
        return []


def calcular_prontidao(perfil, materias_prova):
    notas = [
        nota
        for tema, nota in perfil["dificuldade"].items()
        if tema in materias_prova
    ]
    if len(notas) == 0:
        return 0.0
    media = sum(notas) / len(notas)
    return 1.0 - media


def obter_ponto_mais_fraco(perfil, materias_prova):
    pior_tema = ""
    maior_dificuldade = -1
    for tema in materias_prova:
        nota = perfil["dificuldade"].get(tema)
        if nota is not None and nota > maior_dificuldade:
            pior_tema = tema
            maior_dificuldade = nota
    return pior_tema


def obter_desafios_errados(perfil, desafios_disponiveis):
    # retorna uma lista de (desafio, qtd_erros) para desafios que o aluno errou e ainda não acertou.
    ids_acertados = {item["id"] for item in perfil["histórico"] if item.get("acertou")}
    contagem_erros = {}
    ordem_ids = []

    for item in perfil["histórico"]:
        did = item.get("id")
        if did and not item.get("acertou") and did not in ids_acertados:
            if did not in contagem_erros:
                contagem_erros[did] = 0
                ordem_ids.append(did)
            contagem_erros[did] += 1

    mapa_desafios = {d["id"]: d for d in desafios_disponiveis}
    errados = []
    for did in ordem_ids:
        if did in mapa_desafios:
            errados.append((mapa_desafios[did], contagem_erros[did]))
    return errados


def escolher_proximo_desafio(perfil, desafios_disponiveis):
    # sorteia o próximo desafio dando mais chance para os temas em que o aluno está pior.
    if len(desafios_disponiveis) == 0:
        return None

    ids_acertados = {item["id"] for item in perfil["histórico"] if item.get("acertou")}
    ids_tentados = {item["id"] for item in perfil["histórico"]}
    pendentes = [d for d in desafios_disponiveis if d["id"] not in ids_acertados]
    if len(pendentes) == 0:
        pendentes = desafios_disponiveis

    temas = []
    for d in pendentes:
        if d["conceito"] not in temas:
            temas.append(d["conceito"])

    pesos = [perfil["dificuldade"].get(tema, 0.5) + 0.05 for tema in temas]
    tema_sorteado = random.choices(temas, weights=pesos)[0]

    candidatos = [d for d in pendentes if d["conceito"] == tema_sorteado]
    nunca_tentados = [d for d in candidatos if d["id"] not in ids_tentados]
    if len(nunca_tentados) > 0:
        candidatos = nunca_tentados
    return random.choice(candidatos)


def mostrar_desafio(desafio):
    # imprime o desafio na tela de forma organizada.
    print(f"""
=========================================
  DESAFIO: {desafio['titulo']}
  Conceito: {desafio['conceito']}
=========================================
{desafio['enunciado']}
""")
    for rotulo, chave in [("ENTRADA", "entrada"), ("SAÍDA", "saida"), ("OBSERVAÇÕES", "observacoes")]:
        if desafio.get(chave, "") != "":
            print(f"{rotulo}:\n{desafio[chave]}\n")

    print("EXEMPLOS:")
    for i, exemplo in enumerate(desafio["exemplos"][:MAX_EXEMPLOS_VISIVEIS], start=1):
        print(f"--- Exemplo {i} ---")
        if "teste" in exemplo:
            print(f"Teste:\n{exemplo['teste']}")
        if exemplo.get("entrada", "") != "":
            print(f"Entrada:\n{exemplo['entrada']}")
        print(f"Saída esperada:\n{exemplo['saida']}\n")


def criar_arquivo_resposta(desafio):
    # cria o arquivo resposta.py limpo para o aluno escrever a solução.
    with open(ARQUIVO_RESPOSTA, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"# Desafio: {desafio['titulo']} ({desafio['id']})\n")
        arquivo.write("# Escreva sua solução abaixo e salve o arquivo.\n\n")


def normalizar_saida(texto):
    # remove espaços e quebras de linha sobrando no final para a comparação não falhar à toa.
    linhas = texto.rstrip().split("\n")
    linhas_limpas = [linha.rstrip() for linha in linhas]
    return "\n".join(linhas_limpas)


def rodar_codigo(codigo, entrada):
    # executa um código Python em um processo separado e devolve (stdout, stderr, returncode).
    with open(ARQUIVO_TEMPORARIO, "w", encoding="utf-8") as arquivo:
        arquivo.write(codigo)
    try:
        resultado = subprocess.run(
            [sys.executable, ARQUIVO_TEMPORARIO],
            input=entrada,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=TEMPO_LIMITE,
            env=dict(os.environ, PYTHONIOENCODING="utf-8"),
        )
        return resultado.stdout, resultado.stderr, resultado.returncode
    except subprocess.TimeoutExpired:
        return "", "Tempo esgotado (possível loop infinito).", -1
    finally:
        if os.path.exists(ARQUIVO_TEMPORARIO):
            os.remove(ARQUIVO_TEMPORARIO)


def resumir_texto(texto, limite):
    # encurta textos grandes para não encher o terminal.
    linhas = texto.split("\n")
    if len(linhas) <= limite:
        return texto
    return "\n".join(linhas[:limite]) + f"\n... (mais {len(linhas) - limite} linhas)"


def extrair_erro_python(erro, total_linhas_aluno=None):
    # transforma o traceback do Python em uma mensagem direta indicando a linha no resposta.py.
    erro_limpo = erro.strip()
    if erro_limpo == "":
        return ""

    linhas = erro_limpo.splitlines()
    ultima_linha = linhas[-1]

    # procura a última referência de linha no arquivo temporário
    matches = re.findall(r'File ".*execucao_temporaria\.py", line (\d+)', erro_limpo)
    if matches:
        num_linha = int(matches[-1])
        if total_linhas_aluno is not None and num_linha > total_linhas_aluno:
            return f"Erro ao chamar sua função no teste automático -> {ultima_linha}"
        return f"Linha {num_linha} do resposta.py -> {ultima_linha}"
    return ultima_linha


def testar_solucao(desafio):
    # roda a solução do aluno em todos os testes do desafio e mostra claramente quais falharam.
    try:
        with open(ARQUIVO_RESPOSTA, "r", encoding="utf-8") as arquivo:
            codigo_aluno = arquivo.read()
    except FileNotFoundError:
        print(f"Não encontrei o arquivo {os.path.basename(ARQUIVO_RESPOSTA)}. Ele foi apagado?")
        return None

    total_linhas_aluno = len(codigo_aluno.splitlines())
    testes = desafio.get("testes", desafio["exemplos"])
    total = len(testes)
    acertos = 0
    resultados = []
    erros_detalhados = []
    travou = False
    print()

    for i, teste in enumerate(testes, start=1):
        codigo = codigo_aluno
        if "teste" in teste:
            codigo = codigo_aluno + "\n" + teste["teste"] + "\n"
        entrada = teste.get("entrada", "")
        saida_obtida, erro, codigo_retorno = rodar_codigo(codigo, entrada)
        esperado = normalizar_saida(teste["saida"])
        obtido = normalizar_saida(saida_obtida)

        if codigo_retorno == 0 and esperado == obtido:
            acertos += 1
            resultados.append(f"{i}:OK")
        else:
            resultados.append(f"{i}:ERRO")
            msg_erro = extrair_erro_python(erro, total_linhas_aluno)
            if codigo_retorno != 0 and msg_erro == "":
                msg_erro = f"O programa encerrou com erro (código de saída {codigo_retorno})."
            erros_detalhados.append((i, teste, esperado, obtido, msg_erro, codigo_retorno))
            if erro.startswith("Tempo esgotado"):
                travou = True
                break

    print("Testes -> " + "  ".join(resultados))

    if len(erros_detalhados) > 0:
        numeros_errados = [str(item[0]) for item in erros_detalhados]
        print(f"\nTestes que falharam ({len(erros_detalhados)} de {total}): {', '.join(numeros_errados)}")

        # se todos os testes falharam com o mesmo erro de sintaxe/indentação, mostra uma vez só
        mensagens_unicas = {item[4] for item in erros_detalhados}
        erro_sintaxe_geral = (
            len(mensagens_unicas) == 1
            and any(tipo in next(iter(mensagens_unicas)) for tipo in ("SyntaxError", "IndentationError", "TabError"))
        )

        if erro_sintaxe_geral:
            print(f"\nErro de sintaxe no seu código (impediu todos os testes de rodar):")
            print(f"  {next(iter(mensagens_unicas))}")
        else:
            for numero, teste, esperado, obtido, msg_erro, codigo_retorno in erros_detalhados:
                print(f"\n--- Erro no teste {numero} ---")
                if "teste" in teste:
                    print(f"Chamada executada:\n{resumir_texto(teste['teste'], MAX_LINHAS_MOSTRADAS)}")
                if teste.get("entrada", "") != "":
                    print(f"Entrada:\n{resumir_texto(teste['entrada'], MAX_LINHAS_MOSTRADAS)}")
                if codigo_retorno != 0 and esperado == obtido:
                    print("A saída bateu, mas o programa encerrou com erro.")
                else:
                    esperado_exib = esperado if esperado != "" else "(vazio)"
                    obtido_exib = obtido if obtido != "" else "(vazio)"
                    print(f"Esperado:\n{resumir_texto(esperado_exib, MAX_LINHAS_MOSTRADAS)}")
                    print(f"\nObtido:\n{resumir_texto(obtido_exib, MAX_LINHAS_MOSTRADAS)}")
                if msg_erro != "":
                    print(f"\nMensagem do Python: {msg_erro}")

    if travou:
        print("\nO código travou, então os testes seguintes não foram executados.")
    print(f"\nResultado: {acertos}/{total} testes corretos.")
    return acertos == total


def registrar_resultado(perfil, desafio, acertou):
    # atualiza a dificuldade do tema e guarda a tentativa no histórico.
    tema = desafio["conceito"]
    dificuldade_atual = perfil["dificuldade"].get(tema, 0.5)
    if acertou:
        nova_dificuldade = max(0.0, dificuldade_atual - AJUSTE_ACERTO)
    else:
        nova_dificuldade = min(1.0, dificuldade_atual + AJUSTE_ERRO)
    perfil["dificuldade"][tema] = round(nova_dificuldade, 2)
    perfil["histórico"].append({
        "id": desafio["id"],
        "titulo": desafio["titulo"],
        "conceito": tema,
        "acertou": acertou,
    })
    salvar_perfil(perfil)


def jogar_desafio(perfil, desafio):
    # rodada completa: mostra o desafio, prepara o resposta.py e testa a solução.
    mostrar_desafio(desafio)
    criar_arquivo_resposta(desafio)
    print(f"Escreva sua solução no arquivo {os.path.basename(ARQUIVO_RESPOSTA)} (na pasta do programa) e salve.")
    while True:
        print("""
[ENTER] Testar minha solução
[D] Ver dica
[E] Ver explicação dos exemplos
[P] Desistir...
""")
        opcao = input("O que deseja fazer? ").strip().lower()
        if opcao == "":
            acertou = testar_solucao(desafio)
            if acertou is None:
                continue
            registrar_resultado(perfil, desafio, acertou)
            if acertou:
                print("Parabéns, você acertou!")
                break
            else:
                print("Ainda não foi. Veja acima quais testes falharam, ajuste o resposta.py, salve e teste de novo.")
        elif opcao == "d":
            if desafio.get("dica", "") != "":
                print(f"\nDICA: {desafio['dica']}")
            else:
                print("\nEsse desafio não tem dica.")
        elif opcao == "e":
            if desafio.get("explicacao", "") != "":
                print(f"\nEXPLICAÇÃO: {desafio['explicacao']}")
            else:
                print("\nEsse desafio não tem explicação.")
        elif opcao == "p":
            break
        else:
            print("Opção inválida.")


def revisar_desafios_errados(perfil, desafios_disponiveis):
    # mostra todos os desafios que o aluno errou e ainda não corrigiu, permitindo refazer qualquer um.
    while True:
        errados = obter_desafios_errados(perfil, desafios_disponiveis)
        print("""
=========================================
  DESAFIOS ERRADOS PARA CONSERTAR
=========================================
""")
        if len(errados) == 0:
            print("Parabéns! Você não tem nenhum desafio errado pendente para consertar.")
            input("\nPressione ENTER para voltar ao menu...")
            return

        for i, (desafio, qtd_erros) in enumerate(errados, start=1):
            rotulo_erro = "1 erro" if qtd_erros == 1 else f"{qtd_erros} erros"
            print(f"{i:02d}. [{rotulo_erro}] {desafio['titulo']} ({desafio['conceito']}) - ID: {desafio['id']}")

        escolha = input("\nDigite o número do desafio que quer consertar (ou ENTER para voltar): ").strip()
        if escolha == "":
            return
        if escolha.isdigit():
            indice = int(escolha)
            if 1 <= indice <= len(errados):
                desafio_escolhido = errados[indice - 1][0]
                jogar_desafio(perfil, desafio_escolhido)
                input("\nPressione ENTER para continuar...")
                continue
        print("Número inválido. Tente novamente.")


def main():
    perfil = carregar_perfil()
    todos_desafios = carregar_desafios()
    if len(todos_desafios) == 0:
        print("Não foi possível carregar os desafios. Verifique o arquivo desafios.json.")
        return

    while True:
        print("""
=========================================
  APC ADAPT-EDGE - Configuração Inicial  
=========================================
[1] Prova 1 (até Listas e Tuplas 1)
[2] Prova 2 (Conteúdo completo)
""")
        prova_escolhida = input("Para qual prova você vai estudar? (1 ou 2): ").strip()

        if prova_escolhida == "1":
            materias_prova = MATERIAS_PROVA_1
            nome_prova = "Prova 1"
            break
        elif prova_escolhida == "2":
            materias_prova = MATERIAS_PROVA_2
            nome_prova = "Prova 2"
            break
        else:
            print("Opção inválida! Digite 1 ou 2.\n")

    desafios_disponiveis = [
        d for d in todos_desafios
        if d.get("conceito") in materias_prova and len(d.get("testes", [])) > 0
    ]

    if len(desafios_disponiveis) == 0:
        print(f"Nenhum desafio disponível foi encontrado para a {nome_prova}.")
        return

    while True:
        prontidao = calcular_prontidao(perfil, materias_prova)
        ponto_fraco = obter_ponto_mais_fraco(perfil, materias_prova)
        errados_pendentes = obter_desafios_errados(perfil, desafios_disponiveis)

        porcentagem = round(prontidao * 100)
        cheios = porcentagem // 10
        vazios = 10 - cheios
        barra = "[" + "#" * cheios + "-" * vazios + "]"

        aviso_errados = ""
        if len(errados_pendentes) > 0:
            aviso_errados = f"\nDesafios errados para consertar: {len(errados_pendentes)} (veja a opção [4])"

        print(f"""
=========================================
  APC ADAPT-EDGE - Caça ao Tesouro Lógico  
=========================================
Prontidão para a prova: {porcentagem}% {barra}
Ponto mais fraco até agora: {ponto_fraco}{aviso_errados}

[1] Jogar próximo desafio
[2] Ver meu mapa de dificuldades
[3] Ver histórico
[4] Ver e consertar desafios que errei
[5] Sair
""")
        print()
        escolha = input("Escolha uma das opções acima: ").strip()

        if escolha == "1":
            desafio_sorteado = escolher_proximo_desafio(perfil, desafios_disponiveis)
            if desafio_sorteado is None:
                print("Nenhum desafio disponível.")
            else:
                jogar_desafio(perfil, desafio_sorteado)
            input("\nPressione ENTER para voltar ao menu...")

        elif escolha == "2":
            print(f"""
=========================================
  MAPA DE DIFICULDADES - {nome_prova}
=========================================
""")
            for tema in materias_prova:
                if tema in perfil["dificuldade"]:
                    dominio = round((1.0 - perfil["dificuldade"][tema]) * 100)
                    cheios = dominio // 10
                    vazios = 10 - cheios
                    barra = "[" + "#" * cheios + "-" * vazios + "]"
                    print(f"{tema:<35} {barra} {dominio}%")
            input("\nPressione ENTER para voltar ao menu...")

        elif escolha == "3":
            print("""
=========================================
  HISTÓRICO DE DESAFIOS
=========================================
""")
            if len(perfil["histórico"]) == 0:
                print("Nenhum desafio foi respondido ainda.")
            else:
                total_tentativas = len(perfil["histórico"])
                total_acertos = sum(1 for item in perfil["histórico"] if item.get("acertou"))
                total_erros = total_tentativas - total_acertos
                print(f"Resumo: {total_tentativas} tentativas ({total_acertos} acertos, {total_erros} erros)\n")
                ultimos_registros = perfil["histórico"][-10:]
                for i, item in enumerate(ultimos_registros, start=1):
                    status = "ACERTOU" if item.get("acertou") else "ERROU"
                    print(f"{i:02d}. [{status}] {item['titulo']} ({item['conceito']}) - ID: {item['id']}")
                if len(errados_pendentes) > 0:
                    print(f"\nVocê tem {len(errados_pendentes)} desafio(s) errado(s) pendente(s). Use a opção [4] do menu para ver e consertar.")
            input("\nPressione ENTER para voltar ao menu...")

        elif escolha == "4":
            revisar_desafios_errados(perfil, desafios_disponiveis)

        elif escolha == "5":
            salvar_perfil(perfil)
            print("Progresso salvo. Até a próxima!")
            break

        else:
            print("Opção inválida.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma interrompido. Até a próxima!")
