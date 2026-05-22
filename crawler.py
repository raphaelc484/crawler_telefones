import requests
from bs4 import BeautifulSoup
import re
import threading


DOMINIO = 'https://django-anuncios.solyd.com.br'
URL_AUTOMOVEIS = 'https://django-anuncios.solyd.com.br/automoveis'

LINKS = []
TELEFONES = []

TOTAL_LINKS = 0
PROCESSADOS = 0

LOCK = threading.Lock()

def requisição(url):
    try:
        resposta = requests.get(url)
        if resposta.status_code == 200:
            return resposta.text
        else:
            print('Erro do try')
    except Exception as error:
        print('Erro ao fazer transição')
        return 

def parsing(resposta_html):
    try:
        soup = BeautifulSoup(resposta_html,'html.parser')
        return soup
    except Exception as error:
        print('Erro no parsing')
        return 

def encontrar_links(soup):
    try:
        cards_pai = soup.find('div', class_ = 'ui three doubling link cards')
        cards = cards_pai.find_all('a')
    except Exception as error:
        print('Erro ao encontrar links')
        return 
    links = []
    for link in cards:
        try:
            links.append(link['href'])
        except:
            pass
    return links

def encontrar_telefones(soup):
    try:
        descricao = soup.find_all('div', class_ = 'sixteen wide column')[2].p.get_text().strip()
    except:
        print('Erro ao encotrar telefones')
    regex = re.findall(r"\(?0?([1-9]{2})[ \-\.\)]{0,2}(9[ \-\.]?\d{4})[ \-\.]?(\d{4})", descricao)
    if regex:
        return regex

def mostrar_progresso():
    porcentagem = (PROCESSADOS / TOTAL_LINKS) * 100

    barras = int(porcentagem // 2)

    barra = f"[{'#' * barras}{'-' * (50 - barras)}]"

    print(
        f'\r{barra} {porcentagem:.2f}% '
        f'({PROCESSADOS}/{TOTAL_LINKS})',
        end=''
    )
    
def descobrir_telefones():
    global PROCESSADOS
    while True:
        try:
            with LOCK:
                if not LINKS: 
                    return
                link = LINKS.pop(0)
        except:
            return None
        resposta_anuncio = requisição(DOMINIO + link)
        if resposta_anuncio:
            soup_anuncio = parsing(resposta_anuncio)
            if soup_anuncio:
                telefones = encontrar_telefones(soup_anuncio)
                if telefones:
                    for telefone in telefones:
                        with LOCK:
                            TELEFONES.append(telefone) 
                        salvar_telefone(telefone)
        with LOCK:
            PROCESSADOS += 1
            mostrar_progresso()

def salvar_telefone(telefone):
    telefone_formatado = f'{telefone[0]}{telefone[1]}{telefone[2]}\n'
    try:
        with open('telefones.txt','a') as arquivo:
            arquivo.write(telefone_formatado)
    except:
        print('Erro ao salvar telefone')

if __name__=='__main__':
    resposta_busca = requisição(URL_AUTOMOVEIS)   
    if resposta_busca:
        soup_busca = parsing(resposta_busca)
        if soup_busca:
            LINKS = encontrar_links(soup_busca)
            TOTAL_LINKS = len(LINKS)
            THREADS = []
            for i in range(10):
                t = threading.Thread(target=descobrir_telefones)
                THREADS.append(t)
            for t in THREADS:
                t.start()
            for t in THREADS:
                t.join()
            print('\n')
            print('Finalizado!')
            print(f'Telefones encontrados: {len(TELEFONES)}')

