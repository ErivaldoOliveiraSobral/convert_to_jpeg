# convert-to-jpeg

Conversores locais de imagens para JPEG — 100% offline, sem envio de arquivos para servidores externos.

| Script | Converte | Dependências instaladas automaticamente |
|---|---|---|
| `heic_to_jpeg_converter.py` | `.heic`, `.heif` | `pillow`, `pillow-heif` |
| `dng_to_jpeg_converter.py` | `.dng` | `rawpy`, `pillow`, `piexif` |

---

## Pré-requisitos

- **Python 3.8+** instalado no sistema
  - Windows: [python.org/downloads](https://www.python.org/downloads/) (marque "Add Python to PATH")
  - Linux/WSL: `sudo apt install python3` (geralmente já vem instalado)
  - macOS: `brew install python`

As dependências de cada script são instaladas automaticamente em um ambiente virtual (`.venv`) na **primeira execução**. Nenhum `pip install` manual é necessário.

---

## Tecnologias

| Biblioteca | Usada em | Finalidade |
|---|---|---|
| [Pillow](https://pillow.readthedocs.io/) | ambos | Manipulação de imagem e escrita JPEG |
| [pillow-heif](https://github.com/bigcat88/pillow_heif) | HEIC | Decodificação do formato HEIC/HEIF |
| [rawpy](https://letmaik.github.io/rawpy/) | DNG | Renderização dos dados RAW do sensor da câmera |
| [piexif](https://piexif.readthedocs.io/) | DNG | Leitura e gravação de metadados EXIF |

---

## Como usar

### HEIC / HEIF → JPEG

1. Copie seus arquivos `.heic` ou `.heif` para a mesma pasta do script
2. Execute o script:

```bash
# Linux / WSL / macOS
python3 heic_to_jpeg_converter.py

# Windows (terminal)
python heic_to_jpeg_converter.py

# Windows (sem terminal)
# Clique duplo no arquivo heic_to_jpeg_converter.py
```

### DNG → JPEG

1. Copie seus arquivos `.dng` para a mesma pasta do script
2. Execute o script:

```bash
# Linux / WSL / macOS
python3 dng_to_jpeg_converter.py

# Windows (terminal)
python dng_to_jpeg_converter.py

# Windows (sem terminal)
# Clique duplo no arquivo dng_to_jpeg_converter.py
```

### Primeira execução

Na primeira vez, o script cria automaticamente um ambiente virtual (`.venv`) e instala as dependências. Você verá mensagens como:

```
Configurando ambiente virtual (apenas na primeira vez)...
Instalando dependências no ambiente virtual...
Dependências instaladas. Iniciando conversão...
```

Nas execuções seguintes o processo inicia direto na conversão.

---

## Saída

Os arquivos convertidos são salvos na subpasta `jpeg_converted/` dentro do diretório do script:

```
convert_to_jpeg/
├── heic_to_jpeg_converter.py
├── dng_to_jpeg_converter.py
├── jpeg_converted/          ← criado automaticamente
│   ├── foto1.jpg
│   └── foto2.jpg
└── .venv/                   ← criado automaticamente
```

Ao final da conversão o script exibe um resumo com o número de arquivos convertidos, tamanho original e tamanho do JPEG gerado.

---

## Qualidade da conversão

- **Qualidade JPEG:** 95 (escala 0–100)
- **Chroma subsampling:** 4:4:4 — sem descarte de informação de cor (padrão do Pillow é 4:2:0)
- **Metadados EXIF:** preservados quando disponíveis (data, modelo da câmera, GPS, etc.)
- **Balanço de branco (DNG):** usa o valor registrado pela câmera no momento da captura

---

## Solução de problemas

| Problema | Solução |
|---|---|
| Erro de importação após interrupção na primeira execução | Apague a pasta `.venv` e execute o script novamente |
| `python3: command not found` | Instale o Python ou use `python` em vez de `python3` |
| Arquivo `.dng` convertido sem EXIF | Normal — alguns DNGs contêm tags Adobe que o piexif não suporta; a imagem é salva mesmo assim |
