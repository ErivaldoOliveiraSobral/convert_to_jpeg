"""
Conversor DNG → JPEG (100% local, sem servidores externos)
=======================================================
Como usar:
  Windows:  Clique duplo neste arquivo  OU  python dng_to_jpeg_converter.py
  Linux/WSL: python3 dng_to_jpeg_converter.py

Na primeira execução o script cria um ambiente virtual (.venv) e instala
as dependências automaticamente. Nas próximas execuções já está pronto.
"""

import os
import sys
import subprocess
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
VENV_DIR = SCRIPT_DIR / ".venv"


# ── Stage 1: Venv bootstrap ─────────────────────────────────────────────────

def is_inside_venv() -> bool:
    # sys.prefix difere de sys.base_prefix apenas quando estamos dentro de um virtualenv
    return sys.prefix != sys.base_prefix


def create_venv_and_restart():
    print("Configurando ambiente virtual (apenas na primeira vez)...")
    subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)], check=True)

    # O caminho do executável Python difere entre Windows e Unix
    if sys.platform == "win32":
        venv_python = VENV_DIR / "Scripts" / "python.exe"
    else:
        venv_python = VENV_DIR / "bin" / "python3"

    print("Instalando dependências no ambiente virtual...")
    subprocess.run(
        [str(venv_python), "-m", "pip", "install", "--quiet", "--upgrade",
         "pip", "rawpy", "pillow", "piexif"],
        check=True,
    )
    print("Dependências instaladas. Iniciando conversão...\n")

    # Substitui o processo atual por um novo que roda dentro do venv.
    # os.execv é usado em vez de subprocess.run para que o processo pai
    # não fique vivo como um wrapper ocioso.
    os.execv(str(venv_python), [str(venv_python), str(__file__)])


if not is_inside_venv():
    if sys.platform == "win32":
        venv_python = VENV_DIR / "Scripts" / "python.exe"
    else:
        venv_python = VENV_DIR / "bin" / "python3"

    if venv_python.exists():
        # Venv já existe — entra diretamente nele
        os.execv(str(venv_python), [str(venv_python), str(__file__)])
    else:
        create_venv_and_restart()


# ── Stage 2: Imports (guaranteed to run inside the venv) ────────────────────
try:
    import rawpy
    import piexif
    from PIL import Image
except ImportError:
    print("Erro inesperado: dependências não encontradas no venv.")
    print("Apague a pasta .venv e execute o script novamente.")
    sys.exit(1)

QUALITY = 95
EXTENSIONS = {".dng"}
OUTPUT_DIR = SCRIPT_DIR / "jpeg_converted"


# ── Stage 3: Conversion ──────────────────────────────────────────────────────

def convert():
    dng_files = [
        f for f in SCRIPT_DIR.iterdir()
        if f.is_file() and f.suffix.lower() in EXTENSIONS
    ]

    if not dng_files:
        print("Nenhum arquivo .dng encontrado na pasta.")
        return

    OUTPUT_DIR.mkdir(exist_ok=True)
    print(f"Encontrado(s) {len(dng_files)} arquivo(s). Convertendo...\n")

    success_count, error_count = 0, 0

    for dng_path in dng_files:
        jpeg_path = OUTPUT_DIR / (dng_path.stem + ".jpg")
        try:
            # rawpy decodifica os dados brutos do sensor RAW em um array RGB uint8.
            # Pillow não consegue renderizar pixels RAW — por isso rawpy é necessário.
            with rawpy.imread(str(dng_path)) as raw:
                # use_camera_wb=True: usa o balanço de branco registrado pela câmera
                # output_bps=8: saída em 8 bits por canal, obrigatório para JPEG
                rgb = raw.postprocess(use_camera_wb=True, output_bps=8)

            # rawpy retorna um numpy array; Image.fromarray converte para PIL Image
            img = Image.fromarray(rgb)

            # rawpy não expõe EXIF diretamente. DNG é baseado em TIFF, então
            # piexif consegue ler os metadados (data, ISO, abertura, etc.) do arquivo.
            # try/except porque DNG pode conter tags Adobe customizadas que o
            # piexif não reconhece, o que causaria falha no dump.
            try:
                exif_bytes = piexif.dump(piexif.load(str(dng_path)))
            except Exception:
                exif_bytes = b""

            save_kwargs = {
                "quality": QUALITY,
                # subsampling=0 mantém 4:4:4 (fidelidade total de cor);
                # o padrão do Pillow é 4:2:0, que descarta detalhes de cor
                "subsampling": 0,
                "optimize": True,
            }
            if exif_bytes:
                save_kwargs["exif"] = exif_bytes

            img.save(jpeg_path, "JPEG", **save_kwargs)

            kb_original = dng_path.stat().st_size / 1024
            kb_converted = jpeg_path.stat().st_size / 1024
            print(f"  OK  {dng_path.name}  ->  {jpeg_path.name}")
            print(f"      Original: {kb_original:.0f} KB  |  JPEG: {kb_converted:.0f} KB\n")
            success_count += 1

        except Exception as e:
            print(f"  ERROR  {dng_path.name}: {e}\n")
            error_count += 1

    print("=" * 55)
    print(f"Concluido: {success_count} convertido(s), {error_count} erro(s).")
    print(f"Salvos em: {OUTPUT_DIR}")
    print("=" * 55)


if __name__ == "__main__":
    convert()
    input("\nPressione Enter para fechar...")
