"""Conversão RGB → cinza → binário, usando apenas recursos nativos do Python."""

def ler_bmp_rgb(caminho):
    """Lê BMP não comprimido de 24 bits, inclusive linhas com padding."""
    with open(caminho, "rb") as f:
        dados = f.read()
    if len(dados) < 54 or dados[:2] != b"BM":
        raise ValueError("Use um arquivo BMP válido.")
    def u(a, b):
        return int.from_bytes(dados[a:b], "little")
    offset = u(10, 14)
    cabecalho = u(14, 18)
    largura = int.from_bytes(dados[18:22], "little", signed=True)
    altura_bruta = int.from_bytes(dados[22:26], "little", signed=True)
    if (cabecalho < 40 or largura <= 0 or altura_bruta == 0
            or u(26, 28) != 1 or u(28, 30) != 24 or u(30, 34) != 0):
        raise ValueError("É necessário um BMP RGB 24 bits, sem compressão.")
    altura = abs(altura_bruta)
    passo = (largura * 3 + 3) // 4 * 4
    if offset < 14 + cabecalho or len(dados) < offset + passo * altura:
        raise ValueError("Arquivo incompleto ou inválido.")
    imagem = []
    for y in range(altura):
        linha = []
        origem = altura - 1 - y if altura_bruta > 0 else y
        for x in range(largura):
            i = offset + origem * passo + 3 * x
            b, g, r = dados[i:i + 3]
            linha.append((r, g, b))
        imagem.append(linha)
    return imagem


def nivel_cinza(r, g, b):
    """Luma aproximada BT.601, arredondamento inteiro ao mais próximo."""
    return (299 * r + 587 * g + 114 * b + 500) // 1000


def tons_de_cinza(imagem):
    resultado = []
    for linha in imagem:
        nova_linha = []
        for r, g, b in linha:
            nova_linha.append(nivel_cinza(r, g, b))
        resultado.append(nova_linha)
    return resultado


def binarizar(imagem, limiar=128):
    """Retorna 0 abaixo do limiar e 255 a partir dele."""
    if not 0 <= limiar <= 255:
        raise ValueError("Limiar deve estar entre 0 e 255.")
    return [[255 if pixel >= limiar else 0 for pixel in linha]
            for linha in imagem]


def histograma(imagem):
    h = [0] * 256
    for linha in imagem:
        for pixel in linha:
            h[pixel] += 1
    return h


def limiar_otsu(imagem):
    """Escolhe o limiar que maximiza a variância entre as duas classes.

    A classe baixa contém os níveis 0,...,t; a alta, t+1,...,255.
    Retorna t+1 para a convenção de binarizar(). Em empate, usa o menor t.
    Para uma imagem constante, não existe divisão válida: usa 128.
    """
    h = histograma(imagem)
    n = sum(h)
    soma = sum(i * h[i] for i in range(256))
    n0 = soma0 = 0
    melhor = -1.0
    limiar = 128
    for t in range(255):
        n0 += h[t]
        soma0 += t * h[t]
        n1 = n - n0
        if n0 == 0 or n1 == 0:
            continue
        media0 = soma0 / n0
        media1 = (soma - soma0) / n1
        variancia = (n0 / n) * (n1 / n) * (media0 - media1)**2
        if variancia > melhor:
            melhor = variancia
            limiar = t + 1
    return limiar


def salvar_bmp_mono(caminho, imagem, bits=8):
    """Grava BMP 8 bits (cinza) ou 1 bit (binário) sem bibliotecas."""
    if bits not in (1, 8):
        raise ValueError("Use 1 ou 8 bits.")
    altura, largura = len(imagem), len(imagem[0])
    if any(len(linha) != largura for linha in imagem):
        raise ValueError("A matriz deve ser retangular.")
    if bits == 1 and any(v not in (0, 255) for linha in imagem for v in linha):
        raise ValueError("Imagem de 1 bit deve conter somente 0 e 255.")
    if bits == 8 and any(not 0 <= v <= 255 for linha in imagem for v in linha):
        raise ValueError("Intensidades fora do intervalo de 8 bits.")

    # A paleta BMP usa quatro bytes por cor: B, G, R, reservado.
    niveis = range(256) if bits == 8 else (0, 255)
    paleta = bytes(c for v in niveis for c in (v, v, v, 0))
    bytes_linha = (largura * bits + 7) // 8
    passo = (bytes_linha + 3) // 4 * 4
    padding = bytes(passo - bytes_linha)
    pixel_offset = 54 + len(paleta)
    tamanho = pixel_offset + passo * altura
    def le(v, n):
        return v.to_bytes(n, "little")
    arquivo = (b"BM" + le(tamanho, 4) + bytes(4) + le(pixel_offset, 4))
    info = (le(40, 4) + le(largura, 4) + le(altura, 4) +
            le(1, 2) + le(bits, 2) + le(0, 4) + le(passo * altura, 4) +
            le(2835, 4) + le(2835, 4) + le(len(paleta) // 4, 4) + le(0, 4))
    with open(caminho, "wb") as f:
        f.write(arquivo + info + paleta)
        # BMP positivo armazena as linhas de baixo para cima.
        for linha in reversed(imagem):
            if bits == 8:
                f.write(bytes(linha))
            else:
                bloco = bytearray(bytes_linha)
                for x, v in enumerate(linha):
                    if v == 255:
                        bloco[x // 8] |= 1 << (7 - x % 8)
                f.write(bloco)
            f.write(padding)


def validar_algoritmos():
    assert nivel_cinza(0, 0, 0) == 0
    assert nivel_cinza(255, 255, 255) == 255
    assert nivel_cinza(255, 0, 0) == 76
    assert nivel_cinza(0, 255, 0) == 150
    assert nivel_cinza(0, 0, 255) == 29
    assert binarizar([[0, 127, 128, 255]], 128) == [[0, 0, 255, 255]]
    assert limiar_otsu([[20, 20, 200, 200]]) == 21
    assert binarizar([[20, 20, 200, 200]], 21) == [[0, 0, 255, 255]]
    assert sum(histograma([[0, 0, 255]])) == 3


def executar(caminho="original.bmp"):
    validar_algoritmos()
    rgb = ler_bmp_rgb(caminho)
    cinza = tons_de_cinza(rgb)
    fixo = binarizar(cinza, 128)
    t = limiar_otsu(cinza)
    otsu = binarizar(cinza, t)
    assert set(v for linha in fixo for v in linha) <= {0, 255}
    assert set(v for linha in otsu for v in linha) <= {0, 255}
    salvar_bmp_mono("cinza.bmp", cinza, 8)
    salvar_bmp_mono("binaria_128.bmp", fixo, 1)
    salvar_bmp_mono("binaria_otsu.bmp", otsu, 1)
    n = len(rgb) * len(rgb[0])
    print(f"Dimensões: {len(rgb[0])} × {len(rgb)} pixels")
    print(f"RGB: 3 canais; cinza: 1 canal; binária: 1 bit por pixel.")
    print(f"Dados teóricos RGB: {n*3:,} bytes; cinza: {n:,} bytes; binária: {(n+7)//8:,} bytes (sem padding/cabeçalho).")
    print(f"Limiar de Otsu: {t}")
    for nome, matriz in (("Fixo", fixo), ("Otsu", otsu)):
        brancos = sum(v == 255 for linha in matriz for v in linha)
        print(f"{nome}: {100*brancos/n:.2f}% pixels brancos.")
    return rgb, cinza, fixo, otsu, t

if __name__ == "__main__":
    executar()
