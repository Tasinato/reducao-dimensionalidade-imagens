# Redução da dimensionalidade em imagens com Python puro

**Rafael Tasinato** · Projeto de visão computacional da DIO

Conversão RGB para escala de cinza, binarização por limiar fixo e método de Otsu, usando Python puro — sem OpenCV, NumPy, Pillow ou instruções `import`.

![Comparação: RGB, cinza e binarização](comparacao.webp)

## Objetivos

- Implementar leitura e gravação de BMP diretamente por meio de bytes.
- Converter os três canais RGB em um canal de intensidade (luma BT.601).
- Comparar a binarização com limiar fixo e o método de Otsu.
- Compreender a redução de canais, quantização e perda de informação.
- Validar os resultados com testes automatizados.

## Resultados

| Representação | Bits/pixel | Tamanho bruto teórico | Tamanho BMP real |
|---|---:|---:|---:|
| RGB | 24 | 290.160 bytes | 290.838 bytes |
| Cinza | 8 | 96.720 bytes | 98.422 bytes |
| Binária (T = 128) | 1 | 12.090 bytes | 12.542 bytes |
| Binária (Otsu, T = 104) | 1 | 12.090 bytes | 12.542 bytes |

A redução teórica de dados brutos é de 66,67% para cinza e de 95,83% para binária compactada. A resolução espacial permanece 310 × 312 pixels. A binarização fixa produziu 30,85% de pixels brancos; Otsu, 48,36%. Essas proporções não são métricas de qualidade da segmentação.

## Execução

```bash
git clone https://github.com/Tasinato/reducao-dimensionalidade-imagens.git
cd reducao-dimensionalidade-imagens
python reducao_imagens.py
```

O [notebook executado](Reducao_Dimensionalidade_Imagens.ipynb) apresenta a fundamentação, implementação, testes e referências. Para executá-lo no Jupyter ou Colab, mantenha `original.bmp` no diretório de trabalho. Não é necessário instalar bibliotecas para executar o script.

## Referências científicas

- ITU-R. [Recommendation BT.601](https://www.itu.int/rec/R-REC-BT.601).
- OTSU, N. A Threshold Selection Method from Gray-Level Histograms (1979). [DOI](https://doi.org/10.1109/TSMC.1979.4310076).
- SEZGIN, M.; SANKUR, B. Survey over Image Thresholding Techniques and Quantitative Performance Evaluation (2004). [DOI](https://doi.org/10.1117/1.1631315).
- GOOCH et al. Color2Gray: Salience-Preserving Color Removal (2005). [DOI](https://doi.org/10.1145/1073204.1073241).
- KANAN, C.; COTTRELL, G. W. Color-to-Grayscale: Does the Method Matter in Image Recognition? (2012). [DOI](https://doi.org/10.1371/journal.pone.0029740).

## Imagem de exemplo

O arquivo de entrada foi extraído de um recorte do material de aula e previamente convertido de WebP para BMP. A preparação do formato não faz parte do algoritmo. A reprodução da imagem de terceiros deve respeitar os direitos aplicáveis; para novos experimentos recomenda-se uma imagem própria ou devidamente licenciada.
