import random
import time
import hashlib
from estruturas import ListaJogadores, ArvorePalavras, Ranking
from utils import clear_screen, merge_sort_com_visualizacao

def carregar_palavras(arvore):
    """Lê palavras de um arquivo e as insere na árvore."""
    try:
        with open('palavras.csv', 'r', encoding='utf-8') as file:
            for line in file:
                palavra, categoria, dificuldade = line.strip().split(',')
                arvore.inserir(palavra, categoria, dificuldade)
        print("Banco de palavras carregado com sucesso!")
        return True
    except FileNotFoundError:
        print("ERRO: Arquivo 'palavras.csv' não encontrado.")
        print("Crie um arquivo com o formato: palavra,categoria,dificuldade")
        return False

def game_screen_simplificado(palavra_secreta, jogador_atual):
    """
    Versão simplificada da tela de jogo que não precisa mais do objeto ranking.
    """
    vidas = 5
    letras_erradas = []
    palavra_oculta = ['_' if letra.isalpha() else ' ' for letra in palavra_secreta]

    while vidas > 0 and '_' in palavra_oculta:
        clear_screen(0)
        print(f"Jogador: {jogador_atual.nickname} | Vidas: {vidas}")
        print("Palavra: " + " ".join(palavra_oculta))
        if letras_erradas:
            print(f"Erros: {', '.join(letras_erradas)}")
        palpite = input("\nDigite uma letra ou a palavra completa: ").lower()
        if len(palpite) > 1:
            if palpite == palavra_secreta:
                palavra_oculta = list(palavra_secreta)
            else:
                vidas = 0
        elif len(palpite) == 1 and palpite.isalpha():
            if palpite in palavra_oculta or palpite in letras_erradas:
                print("Você já tentou essa letra.")
            elif palpite in palavra_secreta:
                for i, letra in enumerate(palavra_secreta):
                    if letra == palpite:
                        palavra_oculta[i] = letra
            else:
                vidas -= 1
                letras_erradas.append(palpite)
        time.sleep(1)

    clear_screen(0)
    if vidas > 0:
        pontos = vidas * 20
        print(f"Parabéns, {jogador_atual.nickname}! Você venceu!")
        print(f"A palavra era: {palavra_secreta}")
        print(f"Você fez {pontos} pontos.")
        jogador_atual.historico_pontos.append(pontos)
    else:
        print(f"Que pena, {jogador_atual.nickname}. Você perdeu!")
        print(f"A palavra era: {palavra_secreta}")
    input("\nPressione Enter para continuar...")


def main():
    """Função principal que executa o menu e o loop do jogo."""
    
    API_KEY = "$2a$10$F8OsEWMVQncplofYPC7TduoOSboUnbYKQK4TFfHeIhSEjnqPwJwbK"
    BIN_ID_JOGADORES = "68c6f59dae596e708fee94b7"

    arvore_palavras = ArvorePalavras()
    lista_jogadores = ListaJogadores(BIN_ID_JOGADORES, API_KEY)
    ranking_geral = Ranking()
    
    if not carregar_palavras(arvore_palavras):
        return

    lista_jogadores.carregar_jogadores_online()

    jogador_logado = None
    
    while True:
        clear_screen(0)
        print("\n===== Forca Termo =====")
        if jogador_logado:
            print(f"Bem-vindo(a), {jogador_logado.nickname}")
            print("\n1 - Jogar")
            print("2 - Ver meu histórico de pontuações (com ordenação)")
            print("3 - Ver Ranking Geral")
            print("4 - Logout")
        else:
            print("\n1 - Cadastrar Novo Jogador")
            print("2 - Fazer Login")
            print("3 - Listar Jogadores")
            print("4 - Ver Ranking Geral")

        print("0 - Sair do Jogo")
        opcao = input("Escolha uma opção: ")

        if opcao == '0':
            break 

       
        if not jogador_logado:
            if opcao == '1':
                nickname = input("Digite o nickname desejado: ")
                senha = input("Digite a senha: ")
                if nickname and senha:
                    lista_jogadores.adicionar_jogador(nickname, senha)
                else:
                    print("Nickname e senha não podem ser vazios.")
            elif opcao == '2':
                nickname = input("Digite seu nickname: ")
                senha = input("Digite sua senha: ")
                jogador = lista_jogadores.buscar_jogador_por_nickname(nickname)
                if jogador:
                    senha_digitada_hash = hashlib.sha256(senha.encode('utf-8')).hexdigest()
                    if senha_digitada_hash == jogador.senha_hash:
                        print(f"Login bem-sucedido! Bem-vindo, {jogador.nickname}.")
                        jogador_logado = jogador
                    else:
                        print("Senha incorreta.")
                else:
                    print("Nickname não encontrado.")
            elif opcao == '3':
                lista_jogadores.listar_jogadores()
            elif opcao == '4':
                ranking_geral.exibir_ranking(lista_jogadores)
            
        else: 
            if opcao == '1':
                cat = input("Escolha a categoria (ex: Computador): ")
                dif = input("Escolha a dificuldade (ex: Facil): ")
                palavras = arvore_palavras.buscar_por_criterio(cat, dif)
                if palavras:
                    palavra_sorteada = random.choice(palavras)
                    game_screen_simplificado(palavra_sorteada, jogador_logado)
                    lista_jogadores.salvar_jogadores_online()
                else:
                    print("Nenhuma palavra encontrada.")
            elif opcao == '2':
                if jogador_logado.historico_pontos:
                    historico_ordenado = merge_sort_com_visualizacao(list(jogador_logado.historico_pontos))
                    print(f"\nSeu histórico ordenado: {historico_ordenado}")
                else:
                    print("\nVocê ainda não tem pontuações no histórico.")
            elif opcao == '3':
                ranking_geral.exibir_ranking(lista_jogadores)
            elif opcao == '4':
                jogador_logado = None
        
       
        input("\nPressione Enter para voltar ao menu...")

    print("\nObrigado por jogar!")


if __name__ == "__main__":
    main()