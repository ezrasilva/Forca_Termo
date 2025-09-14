import os
import time

def clear_screen(seconds=1):
    """Limpa o console após um tempo de espera."""
    time.sleep(seconds)
    os.system('cls' if os.name == 'nt' else 'clear')

def merge_sort_com_visualizacao(lista):
    """Ordena a lista usando Merge Sort e exibe os passos."""
    print(f"\nIniciando ordenação do histórico: {lista}")
    time.sleep(1)
    
    if len(lista) > 1:
        meio = len(lista) // 2
        metade_esquerda = lista[:meio]
        metade_direita = lista[meio:]

        print(f"DIVIDINDO: {lista} -> Esquerda: {metade_esquerda}, Direita: {metade_direita}")
        time.sleep(1.5)

        merge_sort_com_visualizacao(metade_esquerda)
        merge_sort_com_visualizacao(metade_direita)

        i = j = k = 0

        while i < len(metade_esquerda) and j < len(metade_direita):
            if metade_esquerda[i] > metade_direita[j]: 
                lista[k] = metade_esquerda[i]
                i += 1
            else:
                lista[k] = metade_direita[j]
                j += 1
            k += 1

        while i < len(metade_esquerda):
            lista[k] = metade_esquerda[i]
            i += 1
            k += 1

        while j < len(metade_direita):
            lista[k] = metade_direita[j]
            j += 1
            k += 1
        
        print(f"MESCLANDO: Esquerda={metade_esquerda}, Direita={metade_direita} -> Resultado: {lista}")
        time.sleep(1.5)
    return lista