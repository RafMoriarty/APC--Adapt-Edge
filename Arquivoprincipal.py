import json
    # criando "caixa de ferramentas" para traduzir dicionários para texto .JSON.
import os
    #biblioteca para ver se o arquivo existe dentro do sistema operacional.
import random
    #biblioteca para sortear coisas. Vamos usar para sortear o próximo desafio.
import subprocess
    #biblioteca para rodar outro programa Python "por fora" e capturar o que ele imprimiu. É assim que vamos testar a solução do aluno.
import sys
    #biblioteca com informações do Python que está rodando. Usamos o sys.executable para saber qual Python usar.

ARQUIVO_PERFIL = "perfil.json"
    #variável constante para não confundir as coisas.
ARQUIVO_DESAFIOS = "desafios.json"
    #variável constante com o nome do arquivo que guarda os exercícios.
ARQUIVO_RESPOSTA = "resposta.py"
    #arquivo onde o aluno escreve a solução do desafio.
ARQUIVO_TEMPORARIO = "execucao_temporaria.py"
    #arquivo que o programa cria só para rodar a solução e apaga logo depois.
TEMPO_LIMITE = 5
    #segundos que a solução do aluno pode demorar em cada teste antes de a gente considerar que travou (loop infinito).
MAX_LINHAS_MOSTRADAS = 10
    #quantas linhas de um texto grande (entrada, saída esperada ou obtida) aparecem na tela quando um teste falha.
AJUSTE_ACERTO = 0.1
    #quanto a dificuldade do tema diminui quando o aluno acerta.
AJUSTE_ERRO = 0.1
    #quanto a dificuldade do tema aumenta quando o aluno erra.
MAX_EXEMPLOS_VISIVEIS = 2
    #quantos exemplos aparecem na tela. A solução é testada com a lista "testes" do desafio (10 ou mais testes), não só com os exemplos.
    
MATERIAS_PROVA_1 = [
    "entrada/saida de dados",
    "variaveis, expressoes e instrucoes",
    "condicionais",
    "iteracao",
    "strings 1",
    "listas e tuplas 1",
]
#As provas tem matérias diferentes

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
    #criando a função que vai salvar o dicionário com o perfil de cada aluno.
    with open(ARQUIVO_PERFIL, "w", encoding="utf-8") as arquivo:
    # open(), Abrimos o arquivo.
    # "w", Se o arquivo não existir criamos o arquivo se já existir sobrescrevemos em cima dele.
    # encoding="utf-8", podemos escrever palavras com acento e ç que serão salvos corretamente.
    # with ... as arquivo:, Da apelido de "arquivo" para essas coisas que fizemos.
        json.dump(perfil, arquivo, indent=4, ensure_ascii=False)
            #dump, despeja o perfil dentro do "arquivo"
            #indent=4, faz o arquivo ser quebrado em 4 linhas e ficar mais fácil de ler
            #ensure_ascii=False, impede o python transformar letras com acento em codigos esquisitos.


def carregar_perfil():
    # função para carregegar o dicionário com o perfil de cada aluno.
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
    #dicionário base onde todo aluno começa com 0.5 (50%) de dificuldade em cada matéria.
    
    perfil = None
    if os.path.exists(ARQUIVO_PERFIL):
    # Verifica se o arquivo já existe na pasta
        try:
            with open(ARQUIVO_PERFIL, "r", encoding="utf-8") as arquivo:
            # Se sim "r" abre o arquivo no mode leitura.
                perfil = json.load(arquivo)
                #define qual o perfil do aluno
                
        except json.JSONDecodeError:
            #Se o arquivo corromper criamos um novo
            print("perfil.json está corrompido. Criando um novo perfil.")
            perfil = None
            
    if perfil is None:
        perfil = {}
        #se não tinha arquivo nenhum ou se deu erro, começa com um dicionário vazio.
    
    perfil.setdefault("dificuldade",{})
    perfil.setdefault("histórico",[])
    #setdefault garante que essas chaves existam no dicionário sem apagar o que já tinha antes.
    
    for tema, valor in dificuldades_padrao.items():
        if tema not in perfil["dificuldade"]:
            perfil["dificuldade"][tema] = valor
            #se entrar uma matéria nova no futuro, ela é adicionada no perfil com 0.5 sem quebrar nada.
            
    salvar_perfil(perfil)
    return perfil
        

def carregar_desafios():
    # Lê o banco de questões do arquivo desafio.json
    with open(ARQUIVO_DESAFIOS, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)
        #json.load traduz o texto do arquivo para uma lista de dicionários no Python.
        
def calcular_prontidao(perfil,materias_prova):
    notas = [
      nota
      for tema, nota in perfil["dificuldade"].items()
      if tema in materias_prova
    ]
    #compreenção de listas para pegar só as notas das matérias que caem na prova escolhida.
    media = sum(notas)/len(notas)
    return 1-media
    #função para calcular média e ver se o aluno está pronto para a prova


def obter_ponto_mais_fraco(perfil,materias_prova):
    pior_tema = ""
    maior_dificuldade = -1
    #começa com -1 porque qualquer dificuldade (de 0 a 1) vai ser maior que isso.
    for tema, nota in perfil["dificuldade"].items():
        if tema in materias_prova and nota > maior_dificuldade:
            pior_tema = tema
            maior_dificuldade = nota
            #vai comparando uma por uma até achar a matéria com a maior dificuldade.
    return pior_tema
    #função para obter qual tema o aluno está pior

def escolher_proximo_desafio(perfil, desafios_disponiveis):
    # função que sorteia o próximo desafio dando mais chance para os temas em que o aluno está pior.
    ids_acertados = [item["id"] for item in perfil["histórico"] if item["acertou"]]
    ids_tentados = [item["id"] for item in perfil["histórico"]]
    #compreensão de listas para separar os desafios que o aluno já acertou e os que já tentou.
    pendentes = [d for d in desafios_disponiveis if d["id"] not in ids_acertados]
    #pendentes são os desafios que o aluno ainda não acertou.
    if len(pendentes) == 0:
        pendentes = desafios_disponiveis
        #se o aluno já acertou tudo, liberamos todos de novo para revisão.

    temas = []
    for d in pendentes:
        if d["conceito"] not in temas:
            temas.append(d["conceito"])
            #monta a lista de temas que ainda têm desafio pendente, sem repetir.

    pesos = [perfil["dificuldade"][tema] + 0.05 for tema in temas]
    #quanto maior a dificuldade, maior o peso. O + 0.05 garante que um tema com dificuldade 0 ainda tenha uma chance mínima.
    tema_sorteado = random.choices(temas, weights=pesos)[0]
    #random.choices sorteia usando os pesos e devolve uma lista, por isso o [0] no final.

    candidatos = [d for d in pendentes if d["conceito"] == tema_sorteado]
    nunca_tentados = [d for d in candidatos if d["id"] not in ids_tentados]
    if len(nunca_tentados) > 0:
        candidatos = nunca_tentados
        #dá preferência para desafios que o aluno nunca viu.
    return random.choice(candidatos)
    #random.choice sorteia um item da lista e devolve o desafio escolhido.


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
        if desafio[chave] != "":
            print(f"{rotulo}:\n{desafio[chave]}\n")
            #só imprime os campos que não estão vazios no desafios.json.

    print("EXEMPLOS:")
    for i, exemplo in enumerate(desafio["exemplos"][:MAX_EXEMPLOS_VISIVEIS], start=1):
        #fatiamento [:2] pega só os primeiros exemplos para mostrar na tela.
        print(f"--- Exemplo {i} ---")
        if "teste" in exemplo:
            print(f"Teste:\n{exemplo['teste']}")
            #desafios de função têm a chave "teste" com a chamada que será executada.
        if exemplo.get("entrada", "") != "":
            print(f"Entrada:\n{exemplo['entrada']}")
            #exemplo.get("entrada", "") devolve "" se a chave não existir, em vez de dar erro.
        print(f"Saída esperada:\n{exemplo['saida']}\n")


def criar_arquivo_resposta(desafio):
    # função que cria o arquivo resposta.py vazio para o aluno escrever a solução.
    with open(ARQUIVO_RESPOSTA, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"# Desafio: {desafio['titulo']} ({desafio['id']})\n")
        arquivo.write("# Escreva sua solução abaixo e salve o arquivo.\n\n")
        #"w" sobrescreve o arquivo, então cada desafio novo começa com o resposta.py limpo.


def normalizar_saida(texto):
    # função que remove espaços e quebras de linha sobrando no final para a comparação não falhar à toa.
    linhas = texto.rstrip().split("\n")
    #rstrip() tira espaços e quebras de linha do final do texto; split("\n") quebra o texto em uma lista de linhas.
    linhas_limpas = [linha.rstrip() for linha in linhas]
    #tira os espaços do final de cada linha. Os espaços do começo ficam, porque importam (ex: desenhar triângulos).
    return "\n".join(linhas_limpas)
    #junta as linhas de volta em um texto só.


def rodar_codigo(codigo, entrada):
    # função que roda um código Python "por fora" e devolve o que ele imprimiu e o erro (se tiver).
    with open(ARQUIVO_TEMPORARIO, "w", encoding="utf-8") as arquivo:
        arquivo.write(codigo)
        #salva o código num arquivo temporário para o Python conseguir executar.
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
        #sys.executable, o Python que está rodando o nosso programa executa o arquivo temporário.
        #input=entrada, é como se o aluno tivesse digitado essa entrada no teclado.
        #capture_output=True, guarda o que o programa imprimiu em vez de mostrar na tela.
        #text=True, devolve texto em vez de bytes.
        #timeout, interrompe o programa se ele passar do tempo limite.
        #env=..., força o UTF-8 para acentos funcionarem igual no Windows.
        return resultado.stdout, resultado.stderr
        #stdout é o que foi impresso e stderr é a mensagem de erro (se o código quebrou).
    except subprocess.TimeoutExpired:
        return "", "Tempo esgotado (possível loop infinito)."
        #se passou do tempo limite, tratamos como erro.
    finally:
        if os.path.exists(ARQUIVO_TEMPORARIO):
            os.remove(ARQUIVO_TEMPORARIO)
            #o finally roda sempre, dando certo ou errado, para apagar o arquivo temporário.


def resumir_texto(texto, limite):
    # função que encurta textos grandes para não encher o terminal.
    linhas = texto.split("\n")
    if len(linhas) <= limite:
        return texto
        #se o texto é pequeno, mostra inteiro.
    return "\n".join(linhas[:limite]) + f"\n... (mais {len(linhas) - limite} linhas)"
    #se o texto é grande, mostra só as primeiras linhas e avisa quantas ficaram de fora.


def testar_solucao(desafio):
    # função que roda a solução do aluno em todos os testes do desafio e diz se acertou tudo.
    try:
        with open(ARQUIVO_RESPOSTA, "r", encoding="utf-8") as arquivo:
            codigo_aluno = arquivo.read()
            #lê tudo que o aluno escreveu no resposta.py.
    except FileNotFoundError:
        print(f"Não encontrei o arquivo {ARQUIVO_RESPOSTA}. Ele foi apagado?")
        return None
        #devolve None para avisar que não deu nem para testar (não conta como erro do aluno).

    testes = desafio.get("testes", desafio["exemplos"])
    #.get("testes", ...) usa a lista "testes" do desafio e, se ele não tiver essa lista, usa os exemplos.
    total = len(testes)
    acertos = 0
    resultados = []
    #guarda "1:OK", "2:ERRO"... para mostrar tudo em uma linha só no final.
    primeiro_erro = None
    #guarda os detalhes do primeiro teste que falhar para mostrar ao aluno.
    travou = False
    print()
    for i, teste in enumerate(testes, start=1):
        codigo = codigo_aluno
        if "teste" in teste:
            codigo = codigo_aluno + "\n" + teste["teste"] + "\n"
            #nos desafios de função, colocamos a chamada de teste logo depois do código do aluno.
        entrada = teste.get("entrada", "")
        saida_obtida, erro = rodar_codigo(codigo, entrada)
        esperado = normalizar_saida(teste["saida"])
        obtido = normalizar_saida(saida_obtida)
        if esperado == obtido:
            acertos += 1
            resultados.append(f"{i}:OK")
        else:
            resultados.append(f"{i}:ERRO")
            if primeiro_erro is None:
                primeiro_erro = (i, teste, esperado, obtido, erro)
                #só guarda o primeiro erro para não poluir o terminal.
            if erro.startswith("Tempo esgotado"):
                travou = True
                break
                #se o código travou, não adianta esperar o tempo limite em todos os testes seguintes.
    print("Testes -> " + "  ".join(resultados))

    if primeiro_erro is not None:
        numero, teste, esperado, obtido, erro = primeiro_erro
        print(f"\nPrimeiro erro: teste {numero}")
        if "teste" in teste:
            print(f"Chamada executada:\n{resumir_texto(teste['teste'], MAX_LINHAS_MOSTRADAS)}")
        if teste.get("entrada", "") != "":
            print(f"Entrada:\n{resumir_texto(teste['entrada'], MAX_LINHAS_MOSTRADAS)}")
            #mostra o que foi usado no teste que falhou, para o aluno conseguir reproduzir o erro.
        print(f"Esperado:\n{resumir_texto(esperado, MAX_LINHAS_MOSTRADAS)}\n\nObtido:\n{resumir_texto(obtido, MAX_LINHAS_MOSTRADAS)}")
        if erro.strip() != "":
            print(f"\nMensagem do Python: {erro.strip().splitlines()[-1]}")
            #splitlines()[-1] pega só a última linha do erro, que é a que diz o que deu errado (ex: NameError).

    if travou:
        print("\nO código travou, então os testes seguintes não foram executados.")
    print(f"\nResultado: {acertos}/{total} testes corretos.")
    return acertos == total
    #só é considerado acerto se passou em todos os testes.


def registrar_resultado(perfil, desafio, acertou):
    # função que atualiza a dificuldade do tema e guarda o desafio no histórico.
    tema = desafio["conceito"]
    dificuldade_atual = perfil["dificuldade"][tema]
    if acertou:
        nova_dificuldade = max(0.0, dificuldade_atual - AJUSTE_ACERTO)
        #max(0.0, ...) impede a dificuldade de ficar negativa.
    else:
        nova_dificuldade = min(1.0, dificuldade_atual + AJUSTE_ERRO)
        #min(1.0, ...) impede a dificuldade de passar de 100%.
    perfil["dificuldade"][tema] = round(nova_dificuldade, 2)
    #round(..., 2) evita números como 0.30000000000000004 por causa da imprecisão dos floats.
    perfil["histórico"].append({
        "id": desafio["id"],
        "titulo": desafio["titulo"],
        "conceito": tema,
        "acertou": acertou,
    })
    #o histórico guarda exatamente as chaves que a opção [3] do menu usa para mostrar.
    salvar_perfil(perfil)
    #salva na hora, assim o progresso não se perde se o programa fechar de repente.


def jogar_desafio(perfil, desafio):
    # função com a rodada completa: mostra o desafio, espera o aluno escrever e testa a solução.
    mostrar_desafio(desafio)
    criar_arquivo_resposta(desafio)
    print(f"Escreva sua solução no arquivo {ARQUIVO_RESPOSTA} (está na mesma pasta do programa) e salve.")
    while True:
        print("""
[ENTER] Testar minha solução
[D] Ver dica
[E] Ver explicação dos exemplos
[P] Desistir...
""")
        opcao = input("O que deseja fazer? ").strip().lower()
        #strip() tira espaços e lower() deixa minúsculo, então "D" e "d" funcionam igual.
        if opcao == "":
            acertou = testar_solucao(desafio)
            if acertou is None:
                continue
                #não deu para testar (arquivo sumiu), então volta para as opções sem registrar nada.
            registrar_resultado(perfil, desafio, acertou)
            #o perfil é um dicionário, então a função altera o mesmo perfil do programa principal, sem precisar devolver nada.
            if acertou:
                print("Parabéns, você acertou!")
                break
                #acertou, então sai da rodada.
            else:
                print("Ainda não foi. Ajuste o resposta.py, salve e teste de novo.")
        elif opcao == "d":
            if desafio["dica"] != "":
                print(f"\nDICA: {desafio['dica']}")
            else:
                print("\nEsse desafio não tem dica.")
        elif opcao == "e":
            if desafio["explicacao"] != "":
                print(f"\nEXPLICAÇÃO: {desafio['explicacao']}")
            else:
                print("\nEsse desafio não tem explicação.")
        elif opcao == "p":
            break
            #sai da rodada sem alterar o perfil.
        else:
            print("Opção inválida.")


#Início do programa
perfil = carregar_perfil()
todos_desafios = carregar_desafios()
#carrega os dois arquivos na memória antes de abrir o menu.


while True:
# Código pra saber para qual prova o aluno está estudando.
    print("""
=========================================
  APC ADAPT-EDGE - Configuração Inicial  
=========================================
[1] Prova 1 (até Listas e Tuplas 1)
[2] Prova 2 (Conteúdo completo)
""")
    prova_escolhida = input("Para qual prova você vai estudar? (1 ou 2): ")

    if prova_escolhida == "1":
        materias_prova = MATERIAS_PROVA_1
        nome_prova = "Prova 1"
        break
    elif prova_escolhida == "2":
        materias_prova = MATERIAS_PROVA_2
        nome_prova = "Prova 2"
        break
    #o break sai desse loop inicial assim que o aluno escolhe uma opção válida.
    else:
        print("Opção inválida! Digite 1 ou 2.\n")


desafios_disponiveis = [
    d for d in todos_desafios if d["conceito"] in materias_prova and len(d["testes"]) > 0
]
#o "and len(d["testes"]) > 0" tira desafios sem testes, porque não dá para corrigir a solução sem eles.
#filtra do banco de questões apenas os desafios que pertencem às matérias da prova escolhida.

while True:
    #loop principal do menu que fica rodando até o aluno escolher sair.
    prontidao = calcular_prontidao(perfil, materias_prova)
    ponto_fraco = obter_ponto_mais_fraco(perfil, materias_prova)
    #atualiza a prontidão e o ponto fraco toda vez que volta para o menu.
    cheios = int(prontidao*10)
    vazios = 10-cheios
    barra = "["+"#"*cheios + "-"*vazios+"]"
    #calcula quantos "#" e "-" vão na barra visual de 10 espaços.
    porcentagem = int(prontidao*100)
    print(f"""
=========================================
  APC ADAPT-EDGE - Caça ao Tesouro Lógico  
=========================================
Prontidão para a prova: {porcentagem}% {barra}
Ponto mais fraco até agora: {ponto_fraco}

[1] Jogar próximo desafio
[2] Ver meu mapa de dificuldades
[3] Ver histórico
[4] Sair
""")
    print()
    escolha = input("Escolha uma das opções acima: ")
    
    
    if escolha == "1":
        desafio_sorteado = escolher_proximo_desafio(perfil, desafios_disponiveis)
        #sorteia o desafio focando nos temas mais fracos do aluno.
        jogar_desafio(perfil, desafio_sorteado)
        #roda a rodada completa (mostrar, esperar, testar, registrar).
        input("\nPressione ENTER para voltar ao menu...")
    
    
    elif escolha == "2":
        print(f"""
=========================================
  MAPA DE DIFICULDADES - {nome_prova}
=========================================
""")
        for tema in materias_prova:
            if tema in perfil["dificuldade"]:
                dominio = int((1-perfil["dificuldade"][tema])*100)
                #transforma a dificuldade (ex: 0.3) em porcentagem de domínio (ex: 70%).
                cheios = dominio // 10
                vazios = 10 - cheios
                barra = "[" + "#"*cheios + "-"*vazios + "]"
                print(f"{tema:<35} {barra} {dominio}%")
                # :<35 reserva 35 espaços para o nome da matéria para deixar todas as barras alinhadas.
        input("\nPressione ENTER para voltar ao menu...")
        #segura a tela para o aluno conseguir ler antes do menu aparecer de novo.
            
            
    elif escolha == "3":
        print("""
=========================================
  HISTÓRICO DE DESAFIOS
=========================================
""")
        if len(perfil["histórico"]) == 0:
            print("Nenhum desafio foi respondido ainda.")
            #verifica se a lista está vazia antes de tentar mostrar alguma coisa.
        else:
            ultimos_registros = perfil["histórico"][-10:]
            #fatiamento [-10:] pega só os últimos 10 desafios feitos para não poluir o terminal.
            for i, item in enumerate(ultimos_registros, start=1):
                #enumerate numera cada item da lista começando do 1.
                status = "ACERTOU" if item["acertou"] else "ERROU"
                #if de uma linha só para escrever ACERTOU se for True e ERROU se for False.
                print(f"{i:02d}. [{status}] {item['titulo']} ({item['conceito']}) - ID: {item['id']}")
        input("\nPressione ENTER para voltar ao menu...")
           
           
    elif escolha == "4":
        salvar_perfil(perfil)
        print("Progresso salvo. Até a próxima!")
        break
        #salva tudo no JSON e encerra o loop principal do programa.
    
    
    else:
        print("Opção inválida.")
    