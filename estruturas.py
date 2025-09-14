import heapq
import requests
import json
import uuid    
import hashlib  

class JogadorNode:
    """Nó que agora armazena nickname e o hash da senha."""
    def __init__(self, id, nickname, senha_hash):
        self.id = id 
        self.nickname = nickname
        self.senha_hash = senha_hash 
        self.historico_pontos = []
        self.proximo = None
        self.anterior = None

class ListaJogadores:
    """TAD que gerencia jogadores com UUID, nickname e senhas com hash."""
    def __init__(self, bin_id, api_key):
        self.head = None
        self.tail = None
        self.BIN_ID = bin_id
        self.API_KEY = api_key
        self.URL = f'https://api.jsonbin.io/v3/b/{self.BIN_ID}'
        self.headers = {
            'Content-Type': 'application/json',
            'X-Master-Key': self.API_KEY
        }

    def adicionar_jogador(self, nickname, senha):

        if self.buscar_jogador_por_nickname(nickname):
            print(f"Erro: O nickname '{nickname}' já está em uso.")
            return None
        
   
        novo_id = str(uuid.uuid4())
        senha_hash = hashlib.sha256(senha.encode('utf-8')).hexdigest()


        novo_jogador = JogadorNode(novo_id, nickname, senha_hash)
        if not self.head:
            self.head = novo_jogador
            self.tail = novo_jogador
        else:
            self.tail.proximo = novo_jogador
            novo_jogador.anterior = self.tail
            self.tail = novo_jogador
        
        print(f"\nJogador '{nickname}' cadastrado com sucesso!")
        self.salvar_jogadores_online() 
        return novo_jogador

    def buscar_jogador_por_nickname(self, nickname):
        """Novo método para encontrar um jogador pelo seu nickname."""
        atual = self.head
        while atual:
            if atual.nickname.lower() == nickname.lower():
                return atual
            atual = atual.proximo
        return None

    def salvar_jogadores_online(self):
        """Salva a lista de jogadores (com nickname e hash) no Bin online."""
        jogadores_para_salvar = []
        atual = self.head
        while atual:
            jogadores_para_salvar.append({
                'id': atual.id,
                'nickname': atual.nickname,
                'senha_hash': atual.senha_hash,
                'historico_pontos': atual.historico_pontos
            })
            atual = atual.proximo
        
        dados = {'jogadores': jogadores_para_salvar}

        try:
            print("Salvando lista de jogadores na nuvem...")
            requests.put(self.URL, headers=self.headers, data=json.dumps(dados), timeout=10)
            print("Lista de jogadores salva com sucesso!")
        except Exception as e:
            print(f"Erro ao salvar lista de jogadores: {e}")

    def carregar_jogadores_online(self):
        """Carrega os jogadores do Bin online ao iniciar o programa."""
        print("\nCarregando jogadores da nuvem...")
        try:
            response = requests.get(self.URL + '/latest', headers=self.headers, timeout=10)
            response.raise_for_status()
            dados = response.json()['record']

            self.head = None
            self.tail = None

            for jogador_data in dados.get('jogadores', []):
                novo_no = JogadorNode(
                    jogador_data['id'],
                    jogador_data['nickname'],
                    jogador_data['senha_hash']
                )
                novo_no.historico_pontos = jogador_data.get('historico_pontos', [])
                
                if not self.head:
                    self.head = novo_no
                    self.tail = novo_no
                else:
                    self.tail.proximo = novo_no
                    novo_no.anterior = self.tail
                    self.tail = novo_no
            print("Jogadores carregados com sucesso!")
        except Exception as e:
            print(f"Erro ao carregar jogadores da nuvem: {e}. Começando com uma lista vazia.")
            self.head = None
            self.tail = None
            
    def listar_jogadores(self):
        print("\n--- Jogadores Cadastrados ---")
        atual = self.head
        if not atual:
            print("Nenhum jogador cadastrado.")
            return
        while atual:
            print(f"Nickname: {atual.nickname}")
            atual = atual.proximo
        print("----------------------------")


class PalavraNode:
    def __init__(self, palavra, categoria, dificuldade):
        self.palavra = palavra
        self.categoria = categoria
        self.dificuldade = dificuldade
        self.esquerda = None
        self.direita = None

class ArvorePalavras:
    def __init__(self):
        self.raiz = None

    def inserir(self, palavra, categoria, dificuldade):
        novo_no = PalavraNode(palavra, categoria, dificuldade)
        if not self.raiz:
            self.raiz = novo_no
        else:
            self._inserir_recursivo(self.raiz, novo_no)

    def _inserir_recursivo(self, no_atual, novo_no):
        if novo_no.palavra < no_atual.palavra:
            if no_atual.esquerda is None:
                no_atual.esquerda = novo_no
            else:
                self._inserir_recursivo(no_atual.esquerda, novo_no)
        else:
            if no_atual.direita is None:
                no_atual.direita = novo_no
            else:
                self._inserir_recursivo(no_atual.direita, novo_no)

    def buscar_por_criterio(self, categoria, dificuldade):
        palavras_encontradas = []
        self._percorrer_em_ordem(self.raiz, palavras_encontradas, categoria, dificuldade)
        return palavras_encontradas

    def _percorrer_em_ordem(self, no, lista, categoria, dificuldade):
        if no:
            self._percorrer_em_ordem(no.esquerda, lista, categoria, dificuldade)
            if no.categoria.lower() == categoria.lower() and no.dificuldade.lower() == dificuldade.lower():
                lista.append(no.palavra)
            self._percorrer_em_ordem(no.direita, lista, categoria, dificuldade)


class Ranking:
    """
    Esta classe agora gera o ranking dinamicamente a partir da lista de jogadores,
    não precisando mais de seu próprio armazenamento online.
    """
    def exibir_ranking(self, lista_de_jogadores):
        """
        Recebe a lista de jogadores, calcula as pontuações e exibe o ranking.
        """
        if not lista_de_jogadores.head:
            print("\nNenhum jogador cadastrado para exibir no ranking.")
            return

        print("\n--- RANKING GERAL ---")
        
        ranking_data = []
        jogador_atual = lista_de_jogadores.head

      
        while jogador_atual:
            
            maior_pontuacao = max(jogador_atual.historico_pontos) if jogador_atual.historico_pontos else 0
            ranking_data.append({
                "nickname": jogador_atual.nickname,
                "pontuacao": maior_pontuacao
            })
            jogador_atual = jogador_atual.proximo

        
        ranking_ordenado = sorted(ranking_data, key=lambda item: item["pontuacao"], reverse=True)

       
        for i, dados in enumerate(ranking_ordenado):
            print(f"{i + 1}º: {dados['nickname']} - {dados['pontuacao']} pontos")
        
        print("--------------------")
