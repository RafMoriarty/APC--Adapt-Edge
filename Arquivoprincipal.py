import json
    # criando "caixa de ferramentas" para traduzir dicionários para texto .JSON.
import os
    # biblioteca para mexer com arquivos e caminhos dentro do sistema operacional.
import random
    # biblioteca para sortear coisas. Vamos usar para sortear o próximo desafio.
import re
    # biblioteca de "expressões regulares" (busca de padrões em texto). Usamos para pescar o número da linha onde o código do aluno deu erro.
import subprocess
    # biblioteca para rodar outro programa Python "por fora" e capturar o que ele imprimiu. É assim que testamos a solução do aluno.
import sys
    # biblioteca com informações do Python que está rodando. Usamos o sys.executable para saber qual Python usar.

PASTA_BASE = os.path.dirname(os.path.abspath(__file__))
    # __file__ é o caminho deste arquivo aqui (Arquivoprincipal.py).
    # abspath pega o caminho completo desde o C:\... e dirname pega só a pasta onde ele está.
    # Isso garante que o programa ache os arquivos na mesma pasta dele, mesmo se você rodar o terminal de outro lugar.
ARQUIVO_PERFIL = os.path.join(PASTA_BASE, "perfil.json")
    # os.path.join junta o caminho da pasta com o nome do arquivo usando a barra certa (/ ou \) do sistema operacional.
    # variável constante com o caminho do arquivo que guarda o perfil e o progresso do aluno.
ARQUIVO_DESAFIOS = os.path.join(PASTA_BASE, "desafios.json")
    # variável constante com o caminho do arquivo que guarda os exercícios.
ARQUIVO_RESPOSTA = os.path.join(PASTA_BASE, "resposta.py")
    # arquivo onde o aluno escreve a solução do desafio.
ARQUIVO_TEMPORARIO = os.path.join(PASTA_BASE, "execucao_temporaria.py")
    # arquivo que o programa cria só para rodar a solução e apaga logo depois.

TEMPO_LIMITE = 5
    # segundos que a solução do aluno pode demorar em cada teste antes de a gente considerar que travou (loop infinito).
MAX_LINHAS_MOSTRADAS = 10
    # quantas linhas de um texto grande (entrada, saída esperada ou obtida) aparecem na tela quando um teste falha.
AJUSTE_ACERTO = 0.1
    # quanto a dificuldade do tema diminui quando o aluno acerta.
AJUSTE_ERRO = 0.1
    # quanto a dificuldade do tema aumenta quando o aluno erra.
MAX_EXEMPLOS_VISIVEIS = 2
    # quantos exemplos aparecem na tela. A solução é testada com a lista "testes" do desafio (10 ou mais testes), não só com os exemplos.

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
    # criando a função que vai salvar o dicionário com o perfil de cada aluno.
    with open(ARQUIVO_PERFIL, "w", encoding="utf-8") as arquivo:
    # open(), abrimos o arquivo.
    # "w", se o arquivo não existir criamos o arquivo; se já existir sobrescrevemos em cima dele.
    # encoding="utf-8", podemos escrever palavras com acento e ç que serão salvas corretamente.
    # with ... as arquivo:, dá apelido de "arquivo" para essa conexão que abrimos.
        json.dump(perfil, arquivo, indent=4, ensure_ascii=False)
            # dump, despeja o perfil dentro do "arquivo".
            # indent=4, quebra o texto com 4 espaços de recuo para ficar bonito e fácil de ler.
            # ensure_ascii=False, impede o Python de transformar letras com acento em códigos esquisitos.


def carregar_perfil():
    # função para carregar o dicionário com o perfil do aluno (ou criar um novo se não existir ou estiver quebrado).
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
    # dicionário base onde todo aluno começa com 0.5 (50%) de dificuldade em cada matéria.

    perfil = None
    if os.path.exists(ARQUIVO_PERFIL):
    # verifica se o arquivo já existe na pasta.
        try:
            with open(ARQUIVO_PERFIL, "r", encoding="utf-8") as arquivo:
            # se sim, "r" abre o arquivo no modo leitura.
                perfil = json.load(arquivo)
                # lê o JSON e transforma de volta em dicionário Python.
        except json.JSONDecodeError:
            # se o arquivo estiver corrompido (ex: alguém mexeu nele e apagou uma chave), avisamos e ignoramos.
            print("perfil.json está corrompido. Criando um novo perfil.")
            perfil = None

    if not isinstance(perfil, dict):
        # isinstance verifica se "perfil" é realmente um dicionário (dict). Se não for (ex: era None ou uma lista solta):
        if perfil is not None:
            print("perfil.json está em formato inválido. Criando um novo perfil.")
        perfil = {}
        # começa com um dicionário vazio.

    if not isinstance(perfil.get("dificuldade"), dict):
        perfil["dificuldade"] = {}
        # garante que a chave "dificuldade" exista e seja um dicionário.
    if not isinstance(perfil.get("histórico"), list):
        perfil["histórico"] = []
        # garante que a chave "histórico" exista e seja uma lista.

    for tema, valor in dificuldades_padrao.items():
        # .items() passa por cada par (nome da matéria, nota padrão) do dicionário.
        atual = perfil["dificuldade"].get(tema)
        # .get(tema) busca a nota atual daquela matéria, ou devolve None se a matéria ainda não existir no perfil.
        if not isinstance(atual, (int, float)) or isinstance(atual, bool):
            # se não tiver nota ou se o valor salvo não for um número (ex: texto ou True/False), coloca o 0.5 padrão.
            perfil["dificuldade"][tema] = valor
        else:
            perfil["dificuldade"][tema] = round(min(1.0, max(0.0, float(atual))), 2)
            # se já tiver uma nota numérica, garante que ela fique presa entre 0.0 e 1.0 e arredonda para 2 casas decimais.

    salvar_perfil(perfil)
    return perfil


def carregar_desafios():
    # lê o banco de questões do arquivo desafios.json.
    try:
        with open(ARQUIVO_DESAFIOS, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
            # json.load traduz o texto do arquivo para o Python.
            if not isinstance(dados, list):
                # confere se o arquivo realmente contém uma lista de desafios.
                print("Erro: desafios.json não contém uma lista de desafios válida.")
                return []
            return dados
    except FileNotFoundError:
        # se o arquivo desafios.json não existir na pasta, avisa sem deixar o programa quebrar com erro feio.
        print(f"Erro: não encontrei o arquivo {os.path.basename(ARQUIVO_DESAFIOS)} em {PASTA_BASE}.")
        # os.path.basename pega só o nome do arquivo ("desafios.json") sem o caminho inteiro da pasta.
        return []
    except json.JSONDecodeError:
        # se o arquivo JSON tiver algum erro de vírgula ou colchete, avisa.
        print(f"Erro: o arquivo {os.path.basename(ARQUIVO_DESAFIOS)} está corrompido.")
        return []


def calcular_prontidao(perfil, materias_prova):
    # função para calcular a média e ver o quanto o aluno está pronto para a prova (de 0.0 a 1.0).
    notas = [
        nota
        for tema, nota in perfil["dificuldade"].items()
        if tema in materias_prova
    ]
    # compreensão de listas para pegar só as dificuldades das matérias que caem na prova escolhida.
    if len(notas) == 0:
        return 0.0
        # evita erro de divisão por zero se a lista vier vazia.
    media = sum(notas) / len(notas)
    return 1.0 - media
    # como 1.0 significa 100% de dificuldade, fazer (1.0 - média) transforma isso em nível de preparo.


def obter_ponto_mais_fraco(perfil, materias_prova):
    # função para descobrir qual matéria da prova o aluno tem a maior dificuldade.
    pior_tema = ""
    maior_dificuldade = -1
    # começa com -1 porque qualquer dificuldade (de 0 a 1) vai ser maior que isso.
    for tema in materias_prova:
        nota = perfil["dificuldade"].get(tema)
        if nota is not None and nota > maior_dificuldade:
            pior_tema = tema
            maior_dificuldade = nota
            # vai comparando uma por uma até achar a matéria com a maior dificuldade.
    return pior_tema


def obter_desafios_errados(perfil, desafios_disponiveis):
    # função que vasculha o histórico e devolve os desafios que o aluno errou e ainda não conseguiu acertar depois.
    ids_acertados = {item["id"] for item in perfil["histórico"] if item.get("acertou")}
    # cria um conjunto { } com os IDs de tudo que o aluno já acertou alguma vez.
    contagem_erros = {}
    # dicionário para contar quantas vezes cada desafio foi errado: {id: qtd}.
    ordem_ids = []
    # lista para manter a ordem em que os erros aconteceram.

    for item in perfil["histórico"]:
        did = item.get("id")
        if did and not item.get("acertou") and did not in ids_acertados:
            # só entra aqui se o aluno errou essa tentativa E nunca acertou esse desafio em outra tentativa.
            if did not in contagem_erros:
                contagem_erros[did] = 0
                ordem_ids.append(did)
                # se é a primeira vez que vemos esse erro, cria a contagem e guarda o ID na ordem.
            contagem_erros[did] += 1
            # soma +1 na quantidade de erros desse desafio.

    mapa_desafios = {d["id"]: d for d in desafios_disponiveis}
    # cria um dicionário {id: desafio_completo} para achar os dados do desafio rápido pelo ID.
    errados = []
    for did in ordem_ids:
        if did in mapa_desafios:
            errados.append((mapa_desafios[did], contagem_erros[did]))
            # guarda uma tupla com (dicionário do desafio, quantidade de erros).
    return errados


def escolher_proximo_desafio(perfil, desafios_disponiveis):
    # função que sorteia o próximo desafio dando mais chance para os temas em que o aluno está pior.
    if len(desafios_disponiveis) == 0:
        return None
        # se não houver nenhum desafio disponível, devolve None.

    ids_acertados = {item["id"] for item in perfil["histórico"] if item.get("acertou")}
    ids_tentados = {item["id"] for item in perfil["histórico"]}
    # compreensão de conjuntos para separar os desafios que o aluno já acertou e os que já tentou.
    pendentes = [d for d in desafios_disponiveis if d["id"] not in ids_acertados]
    # pendentes são os desafios que o aluno ainda não acertou.
    if len(pendentes) == 0:
        pendentes = desafios_disponiveis
        # se o aluno já acertou tudo, liberamos todos de novo para revisão.

    temas = []
    for d in pendentes:
        if d["conceito"] not in temas:
            temas.append(d["conceito"])
            # monta a lista de temas que ainda têm desafio pendente, sem repetir.

    pesos = [perfil["dificuldade"].get(tema, 0.5) + 0.05 for tema in temas]
    # quanto maior a dificuldade, maior o peso. O + 0.05 garante que um tema com dificuldade 0 ainda tenha uma chance mínima.
    tema_sorteado = random.choices(temas, weights=pesos)[0]
    # random.choices sorteia usando os pesos e devolve uma lista, por isso o [0] no final.

    candidatos = [d for d in pendentes if d["conceito"] == tema_sorteado]
    nunca_tentados = [d for d in candidatos if d["id"] not in ids_tentados]
    if len(nunca_tentados) > 0:
        candidatos = nunca_tentados
        # dá preferência para desafios que o aluno nunca viu.
    return random.choice(candidatos)
    # random.choice sorteia um item da lista e devolve o desafio escolhido.


def mostrar_desafio(desafio):
    # função que imprime o desafio na tela de forma organizada.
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
            # só imprime os campos que existem e não estão vazios no desafios.json.

    print("EXEMPLOS:")
    for i, exemplo in enumerate(desafio["exemplos"][:MAX_EXEMPLOS_VISIVEIS], start=1):
        # fatiamento [:2] pega só os primeiros exemplos para mostrar na tela.
        print(f"--- Exemplo {i} ---")
        if "teste" in exemplo:
            print(f"Teste:\n{exemplo['teste']}")
            # desafios de função têm a chave "teste" com a chamada que será executada.
        if exemplo.get("entrada", "") != "":
            print(f"Entrada:\n{exemplo['entrada']}")
            # exemplo.get("entrada", "") devolve "" se a chave não existir, em vez de dar erro.
        print(f"Saída esperada:\n{exemplo['saida']}\n")


def criar_arquivo_resposta(desafio):
    # função que cria o arquivo resposta.py vazio para o aluno escrever a solução.
    with open(ARQUIVO_RESPOSTA, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"# Desafio: {desafio['titulo']} ({desafio['id']})\n")
        arquivo.write("# Escreva sua solução abaixo e salve o arquivo.\n\n")
        # "w" sobrescreve o arquivo, então cada desafio novo começa com o resposta.py limpo.


def normalizar_saida(texto):
    # função que remove espaços e quebras de linha sobrando no final para a comparação não falhar à toa.
    linhas = texto.rstrip().split("\n")
    # rstrip() tira espaços e quebras de linha do final do texto; split("\n") quebra o texto em uma lista de linhas.
    linhas_limpas = [linha.rstrip() for linha in linhas]
    # tira os espaços do final de cada linha. Os espaços do começo ficam, porque importam (ex: desenhar triângulos).
    return "\n".join(linhas_limpas)
    # junta as linhas de volta em um texto só.


def rodar_codigo(codigo, entrada):
    # função que roda um código Python "por fora" e devolve o que ele imprimiu, o erro e o código de saída.
    with open(ARQUIVO_TEMPORARIO, "w", encoding="utf-8") as arquivo:
        arquivo.write(codigo)
        # salva o código num arquivo temporário para o Python conseguir executar.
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
        # sys.executable, o Python que está rodando o nosso programa executa o arquivo temporário.
        # input=entrada, é como se o aluno tivesse digitado essa entrada no teclado.
        # capture_output=True, guarda o que o programa imprimiu em vez de mostrar na tela.
        # text=True, devolve texto em vez de bytes.
        # timeout, interrompe o programa se ele passar do tempo limite.
        # env=..., força o UTF-8 para acentos funcionarem igual no Windows.
        return resultado.stdout, resultado.stderr, resultado.returncode
        # stdout é o que foi impresso, stderr é a mensagem de erro e returncode é 0 se terminou bem (ou outro número se deu erro).
    except subprocess.TimeoutExpired:
        return "", "Tempo esgotado (possível loop infinito).", -1
        # se passou do tempo limite, tratamos como erro e devolvemos -1 como código de retorno.
    finally:
        if os.path.exists(ARQUIVO_TEMPORARIO):
            os.remove(ARQUIVO_TEMPORARIO)
            # o finally roda sempre, dando certo ou errado, para apagar o arquivo temporário.


def resumir_texto(texto, limite):
    # função que encurta textos grandes para não encher o terminal.
    linhas = texto.split("\n")
    if len(linhas) <= limite:
        return texto
        # se o texto é pequeno, mostra inteiro.
    return "\n".join(linhas[:limite]) + f"\n... (mais {len(linhas) - limite} linhas)"
    # se o texto é grande, mostra só as primeiras linhas e avisa quantas ficaram de fora.


def extrair_erro_python(erro, total_linhas_aluno=None):
    # função que limpa aquela mensagem gigante de erro do Python e mostra exatamente a linha do resposta.py que falhou.
    erro_limpo = erro.strip()
    if erro_limpo == "":
        return ""

    linhas = erro_limpo.splitlines()
    # splitlines() quebra o texto do erro em uma lista de linhas.
    ultima_linha = linhas[-1]
    # a última linha é sempre o resumo do erro (ex: "NameError: name 'x' is not defined").

    matches = re.findall(r'File ".*execucao_temporaria\.py", line (\d+)', erro_limpo)
    # re.findall procura no erro todas as vezes que aparece o arquivo temporário e captura o número da linha (\d+).
    if matches:
        num_linha = int(matches[-1])
        # pega o último número de linha encontrado (que é onde o erro realmente aconteceu).
        if total_linhas_aluno is not None and num_linha > total_linhas_aluno:
            # nos desafios de função, a chamada de teste é colada no final do arquivo temporário (depois do código do aluno).
            # se a linha do erro for maior que o arquivo do aluno, o erro foi na hora de chamar a função dele (ex: nome errado ou faltando argumento).
            return f"Erro ao chamar sua função no teste automático -> {ultima_linha}"
        return f"Linha {num_linha} do resposta.py -> {ultima_linha}"
    return ultima_linha


def testar_solucao(desafio):
    # função que roda a solução do aluno em todos os testes do desafio e mostra claramente quais falharam.
    try:
        with open(ARQUIVO_RESPOSTA, "r", encoding="utf-8") as arquivo:
            codigo_aluno = arquivo.read()
            # lê tudo que o aluno escreveu no resposta.py.
    except FileNotFoundError:
        print(f"Não encontrei o arquivo {os.path.basename(ARQUIVO_RESPOSTA)}. Ele foi apagado?")
        return None
        # devolve None para avisar que não deu nem para testar (não conta como erro do aluno).

    total_linhas_aluno = len(codigo_aluno.splitlines())
    # conta quantas linhas tem o arquivo do aluno para saber se um eventual erro foi no código dele ou na chamada do teste.
    testes = desafio.get("testes", desafio["exemplos"])
    # .get("testes", ...) usa a lista "testes" do desafio e, se ele não tiver essa lista, usa os exemplos.
    total = len(testes)
    acertos = 0
    resultados = []
    # guarda "1:OK", "2:ERRO"... para mostrar tudo em uma linha só no final.
    erros_detalhados = []
    # guarda os detalhes de todos os testes que falharam para exibir depois.
    travou = False
    print()

    for i, teste in enumerate(testes, start=1):
        codigo = codigo_aluno
        if "teste" in teste:
            codigo = codigo_aluno + "\n" + teste["teste"] + "\n"
            # nos desafios de função, colocamos a chamada de teste logo depois do código do aluno.
        entrada = teste.get("entrada", "")
        saida_obtida, erro, codigo_retorno = rodar_codigo(codigo, entrada)
        esperado = normalizar_saida(teste["saida"])
        obtido = normalizar_saida(saida_obtida)

        if codigo_retorno == 0 and esperado == obtido:
            # só conta acerto se o programa terminou sem erros (codigo_retorno == 0) E a saída bateu com o esperado.
            acertos += 1
            resultados.append(f"{i}:OK")
        else:
            resultados.append(f"{i}:ERRO")
            msg_erro = extrair_erro_python(erro, total_linhas_aluno)
            if codigo_retorno != 0 and msg_erro == "":
                msg_erro = f"O programa encerrou com erro (código de saída {codigo_retorno})."
            erros_detalhados.append((i, teste, esperado, obtido, msg_erro, codigo_retorno))
            # guarda a tupla com tudo o que aconteceu nesse teste que falhou.
            if erro.startswith("Tempo esgotado"):
                travou = True
                break
                # se o código travou, não adianta esperar o tempo limite em todos os testes seguintes.

    print("Testes -> " + "  ".join(resultados))

    if len(erros_detalhados) > 0:
        numeros_errados = [str(item[0]) for item in erros_detalhados]
        print(f"\nTestes que falharam ({len(erros_detalhados)} de {total}): {', '.join(numeros_errados)}")

        mensagens_unicas = {item[4] for item in erros_detalhados}
        # cria um conjunto { } com as mensagens de erro. Se todos os testes deram o exato mesmo erro, o conjunto tem tamanho 1.
        erro_sintaxe_geral = (
            len(mensagens_unicas) == 1
            and any(tipo in next(iter(mensagens_unicas)) for tipo in ("SyntaxError", "IndentationError", "TabError"))
        )
        # verifica se é um erro de escrita/indentação que impediu o arquivo inteiro de rodar, para não repetir a mesma mensagem 10 vezes.

        if erro_sintaxe_geral:
            print(f"\nErro de sintaxe no seu código (impediu todos os testes de rodar):")
            print(f"  {next(iter(mensagens_unicas))}")
            # next(iter(...)) é o jeito de pegar o único item que está dentro do conjunto.
        else:
            for numero, teste, esperado, obtido, msg_erro, codigo_retorno in erros_detalhados:
                print(f"\n--- Erro no teste {numero} ---")
                if "teste" in teste:
                    print(f"Chamada executada:\n{resumir_texto(teste['teste'], MAX_LINHAS_MOSTRADAS)}")
                if teste.get("entrada", "") != "":
                    print(f"Entrada:\n{resumir_texto(teste['entrada'], MAX_LINHAS_MOSTRADAS)}")
                    # mostra o que foi usado no teste que falhou, para o aluno conseguir reproduzir o erro.
                if codigo_retorno != 0 and esperado == obtido:
                    print("A saída bateu, mas o programa encerrou com erro.")
                else:
                    esperado_exib = esperado if esperado != "" else "(vazio)"
                    obtido_exib = obtido if obtido != "" else "(vazio)"
                    # se a saída for vazia, escreve "(vazio)" na tela para não ficar um buraco em branco confuso.
                    print(f"Esperado:\n{resumir_texto(esperado_exib, MAX_LINHAS_MOSTRADAS)}")
                    print(f"\nObtido:\n{resumir_texto(obtido_exib, MAX_LINHAS_MOSTRADAS)}")
                if msg_erro != "":
                    print(f"\nMensagem do Python: {msg_erro}")

    if travou:
        print("\nO código travou, então os testes seguintes não foram executados.")
    print(f"\nResultado: {acertos}/{total} testes corretos.")
    return acertos == total
    # só é considerado acerto se passou em todos os testes.


def registrar_resultado(perfil, desafio, acertou):
    # função que atualiza a dificuldade do tema e guarda o desafio no histórico.
    tema = desafio["conceito"]
    dificuldade_atual = perfil["dificuldade"].get(tema, 0.5)
    if acertou:
        nova_dificuldade = max(0.0, dificuldade_atual - AJUSTE_ACERTO)
        # max(0.0, ...) impede a dificuldade de ficar negativa.
    else:
        nova_dificuldade = min(1.0, dificuldade_atual + AJUSTE_ERRO)
        # min(1.0, ...) impede a dificuldade de passar de 100%.
    perfil["dificuldade"][tema] = round(nova_dificuldade, 2)
    # round(..., 2) evita números como 0.30000000000000004 por causa da imprecisão dos floats.
    perfil["histórico"].append({
        "id": desafio["id"],
        "titulo": desafio["titulo"],
        "conceito": tema,
        "acertou": acertou,
    })
    # o histórico guarda exatamente as chaves que as outras opções do menu usam para mostrar.
    salvar_perfil(perfil)
    # salva na hora, assim o progresso não se perde se o programa fechar de repente.


def jogar_desafio(perfil, desafio):
    # função com a rodada completa: mostra o desafio, espera o aluno escrever e testa a solução.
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
        # strip() tira espaços e lower() deixa minúsculo, então "D" e "d" funcionam igual.
        if opcao == "":
            acertou = testar_solucao(desafio)
            if acertou is None:
                continue
                # não deu para testar (arquivo sumiu), então volta para as opções sem registrar nada.
            registrar_resultado(perfil, desafio, acertou)
            # o perfil é um dicionário, então a função altera o mesmo perfil do programa principal, sem precisar devolver nada.
            if acertou:
                print("Parabéns, você acertou!")
                break
                # acertou, então sai da rodada.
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
            # sai da rodada sem alterar o perfil.
        else:
            print("Opção inválida.")


def revisar_desafios_errados(perfil, desafios_disponiveis):
    # função da opção [4] do menu: lista todos os desafios que o aluno errou e ainda não corrigiu, deixando refazer qualquer um.
    while True:
        errados = obter_desafios_errados(perfil, desafios_disponiveis)
        # atualiza a lista toda vez que volta para essa tela (se o aluno acertar um, ele some da lista).
        print("""
=========================================
  DESAFIOS ERRADOS PARA CONSERTAR
=========================================
""")
        if len(errados) == 0:
            print("Parabéns! Você não tem nenhum desafio errado pendente para consertar.")
            input("\nPressione ENTER para voltar ao menu...")
            return
            # return encerra a função e volta direto para o menu principal.

        for i, (desafio, qtd_erros) in enumerate(errados, start=1):
            # desenpacota a tupla (desafio, qtd_erros) numerando a partir do 1.
            rotulo_erro = "1 erro" if qtd_erros == 1 else f"{qtd_erros} erros"
            # if de uma linha só para ajustar o singular/plural da palavra "erro".
            print(f"{i:02d}. [{rotulo_erro}] {desafio['titulo']} ({desafio['conceito']}) - ID: {desafio['id']}")
            # :02d formata o número com 2 dígitos (ex: 01, 02...).

        escolha = input("\nDigite o número do desafio que quer consertar (ou ENTER para voltar): ").strip()
        if escolha == "":
            return
            # se só apertar ENTER, volta ao menu principal.
        if escolha.isdigit():
            # .isdigit() verifica se o que o usuário digitou contém apenas números (evita erro no int()).
            indice = int(escolha)
            if 1 <= indice <= len(errados):
                desafio_escolhido = errados[indice - 1][0]
                # indice - 1 porque a lista começa em 0, e [0] para pegar o desafio dentro da tupla (desafio, qtd_erros).
                jogar_desafio(perfil, desafio_escolhido)
                input("\nPressione ENTER para continuar...")
                continue
        print("Número inválido. Tente novamente.")


def main():
    # função principal que organiza o fluxo do programa inteiro.
    perfil = carregar_perfil()
    todos_desafios = carregar_desafios()
    # carrega os dois arquivos na memória antes de abrir o menu.
    if len(todos_desafios) == 0:
        print("Não foi possível carregar os desafios. Verifique o arquivo desafios.json.")
        return
        # se não conseguiu ler nenhum desafio, encerra o programa.

    while True:
        # código pra saber para qual prova o aluno está estudando.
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
            # o break sai desse loop inicial assim que o aluno escolhe uma opção válida.
        else:
            print("Opção inválida! Digite 1 ou 2.\n")

    desafios_disponiveis = [
        d for d in todos_desafios
        if d.get("conceito") in materias_prova and len(d.get("testes", [])) > 0
    ]
    # filtra do banco de questões apenas os desafios das matérias da prova escolhida.
    # o "and len(d.get("testes", [])) > 0" tira desafios sem testes, porque não dá para corrigir a solução sem eles.

    if len(desafios_disponiveis) == 0:
        print(f"Nenhum desafio disponível foi encontrado para a {nome_prova}.")
        return

    while True:
        # loop principal do menu que fica rodando até o aluno escolher sair.
        prontidao = calcular_prontidao(perfil, materias_prova)
        ponto_fraco = obter_ponto_mais_fraco(perfil, materias_prova)
        errados_pendentes = obter_desafios_errados(perfil, desafios_disponiveis)
        # atualiza a prontidão, o ponto fraco e a lista de erros toda vez que volta para o menu.

        porcentagem = round(prontidao * 100)
        cheios = porcentagem // 10
        # // faz a divisão inteira (ex: 75 // 10 = 7) para saber quantos "#" cabem na barra de 10 blocos.
        vazios = 10 - cheios
        barra = "[" + "#" * cheios + "-" * vazios + "]"

        aviso_errados = ""
        if len(errados_pendentes) > 0:
            aviso_errados = f"\nDesafios errados para consertar: {len(errados_pendentes)} (veja a opção [4])"
            # se tiver algum desafio errado pendente, monta um aviso extra para aparecer no cabeçalho do menu.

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
            # sorteia o desafio focando nos temas mais fracos do aluno.
            if desafio_sorteado is None:
                print("Nenhum desafio disponível.")
            else:
                jogar_desafio(perfil, desafio_sorteado)
                # roda a rodada completa (mostrar, esperar, testar, registrar).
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
                    # transforma a dificuldade (ex: 0.3) em porcentagem de domínio (ex: 70%).
                    cheios = dominio // 10
                    vazios = 10 - cheios
                    barra = "[" + "#" * cheios + "-" * vazios + "]"
                    print(f"{tema:<35} {barra} {dominio}%")
                    # :<35 reserva 35 espaços para o nome da matéria para deixar todas as barras alinhadas.
            input("\nPressione ENTER para voltar ao menu...")
            # segura a tela para o aluno conseguir ler antes do menu aparecer de novo.

        elif escolha == "3":
            print("""
=========================================
  HISTÓRICO DE DESAFIOS
=========================================
""")
            if len(perfil["histórico"]) == 0:
                print("Nenhum desafio foi respondido ainda.")
                # verifica se a lista está vazia antes de tentar mostrar alguma coisa.
            else:
                total_tentativas = len(perfil["histórico"])
                total_acertos = sum(1 for item in perfil["histórico"] if item.get("acertou"))
                # soma 1 para cada item do histórico em que "acertou" for True.
                total_erros = total_tentativas - total_acertos
                print(f"Resumo: {total_tentativas} tentativas ({total_acertos} acertos, {total_erros} erros)\n")
                ultimos_registros = perfil["histórico"][-10:]
                # fatiamento [-10:] pega só os últimos 10 desafios feitos para não poluir o terminal.
                for i, item in enumerate(ultimos_registros, start=1):
                    # enumerate numera cada item da lista começando do 1.
                    status = "ACERTOU" if item.get("acertou") else "ERROU"
                    # if de uma linha só para escrever ACERTOU se for True e ERROU se for False.
                    print(f"{i:02d}. [{status}] {item['titulo']} ({item['conceito']}) - ID: {item['id']}")
                if len(errados_pendentes) > 0:
                    print(f"\nVocê tem {len(errados_pendentes)} desafio(s) errado(s) pendente(s). Use a opção [4] do menu para ver e consertar.")
            input("\nPressione ENTER para voltar ao menu...")

        elif escolha == "4":
            revisar_desafios_errados(perfil, desafios_disponiveis)
            # abre a tela de revisão para refazer os desafios errados.

        elif escolha == "5":
            salvar_perfil(perfil)
            print("Progresso salvo. Até a próxima!")
            break
            # salva tudo no JSON e encerra o loop principal do programa.

        else:
            print("Opção inválida.")


if __name__ == "__main__":
    # padrão do Python: garante que a função main() só rode se este arquivo for executado diretamente (e não importado por outro código).
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # captura se o usuário apertar Ctrl+C ou Ctrl+Z/Ctrl+D para fechar o terminal, evitando aquela tela vermelha de erro.
        print("\nPrograma interrompido. Até a próxima!")