import os
import shutil  # Biblioteca nativa adicionada para manipulação e limpeza de diretórios
from PIL import Image

def verificar_canto_limpo(foto_rgba, box, threshold=242):
    """
    Recorta a região onde o selo ficaria e calcula a cor média.
    Retorna True se for fundo branco ou transparente (canto limpo).
    Retorna False se houver propaganda/informação ali.
    """
    # Corta apenas o pedaço do canto superior direito
    regiao = foto_rgba.crop(box)
    
    # Redimensiona para 1x1 para obter a média exata de cor da área
    pixel_medio = regiao.resize((1, 1), Image.Resampling.BILINEAR)
    r, g, b, a = pixel_medio.getpixel((0, 0))
    
    # Se a região for majoritariamente transparente, está limpa
    if a < 30:
        return True
        
    # Se o R, G e B forem maiores que o limite (ex: 242), consideramos fundo branco
    if r >= threshold and g >= threshold and b >= threshold:
        return True
        
    return False

def aplicar_selo_inteligente(pasta_entrada, pasta_saida, caminho_selo, opacidade=0.75):
    """
    Aplica o selo no canto superior direito. Se houver conteúdo ali,
    desvia automaticamente para o canto inferior direito.
    Limpa a pasta de saída antes de iniciar o processamento para garantir um estado limpo.
    """
    PROP_SELO = 210 / 1080   
    PROP_MARGEM = 30 / 1080  

    # --- TRAVA DE SEGURANÇA (GUARD RAIL) ---
    # Evita que o usuário aponte a saída para a mesma pasta de entrada e perca as fotos originais
    if os.path.abspath(pasta_entrada) == os.path.abspath(pasta_saida):
        print("❌ ERRO CRÍTICO: A pasta de entrada e a pasta de saída não podem ser a mesma!")
        print("Operação abortada para proteger suas imagens originais.")
        return

    # --- CICLO DE LIMPEZA (CLEAN BUILD) ---
    if os.path.exists(pasta_saida):
        print(f"🧹 Pasta de saída existente detectada. Limpando resultados anteriores em '{pasta_saida}'...")
        try:
            shutil.rmtree(pasta_saida)
        except Exception as e:
            print(f"⚠️ Não foi possível limpar a pasta completamente (pode haver algum arquivo aberto): {e}")
    
    # Recria a pasta de saída completamente vazia
    os.makedirs(pasta_saida, exist_ok=True)
    
    if not os.path.exists(caminho_selo):
        print(f"Erro: O selo não foi encontrado em '{caminho_selo}'")
        return

    extensoes_suportadas = ('.png', '.jpg', '.jpeg')
    imagens = [f for f in os.listdir(pasta_entrada) if f.lower().endswith(extensoes_suportadas)]
    
    if not imagens:
        print("Nenhuma imagem suportada encontrada na pasta.")
        return

    print(f"🚀 Iniciando processamento inteligente de {len(imagens)} imagens...")

    for nome_arquivo in imagens:
        caminho_foto = os.path.join(pasta_entrada, nome_arquivo)
        extensao = os.path.splitext(nome_arquivo)[1].lower()
        
        with Image.open(caminho_foto) as foto, Image.open(caminho_selo) as selo:
            foto_rgba = foto.convert("RGBA")
            selo_rgba = selo.convert("RGBA")
            
            largura_foto, altura_foto = foto_rgba.size
            
            # 1. Redimensionamento e opacidade do selo
            tamanho_dinamico = int(largura_foto * PROP_SELO)
            selo_redimensionado = selo_rgba.resize((tamanho_dinamico, tamanho_dinamico), Image.Resampling.LANCZOS)
            
            r, g, b, a = selo_redimensionado.split()
            a = a.point(lambda p: int(p * opacidade))
            selo_redimensionado = Image.merge("RGBA", (r, g, b, a))
            
            # 2. Configuração de Margens
            margem = int(largura_foto * PROP_MARGEM)
            
            # Coordenadas padrão (Canto Superior Direito)
            posicao_x = largura_foto - tamanho_dinamico - margem
            posicao_y_superior = margem
            
            # Define a área de checagem do topo direito
            box_checagem = (posicao_x, posicao_y_superior, posicao_x + tamanho_dinamico, posicao_y_superior + tamanho_dinamico)
            
            # 3. Tomada de decisão baseada no fundo
            if verificar_canto_limpo(foto_rgba, box_checagem, threshold=242):
                posicao_y = posicao_y_superior
                local_aplicado = "Superior Direito (Fundo Limpo)"
            else:
                # Desvia para o Canto Inferior Direito se houver propaganda no topo
                posicao_y = altura_foto - tamanho_dinamico - margem
                local_aplicado = "⚠️ Inferior Direito (Detectado conteúdo no topo)"
            
            # 4. Composição das camadas
            camada_selo = Image.new("RGBA", foto_rgba.size, (0, 0, 0, 0))
            camada_selo.paste(selo_redimensionado, (posicao_x, posicao_y))
            foto_final_rgba = Image.alpha_composite(foto_rgba, camada_selo)
            
            # 5. Salvamento inteligente
            caminho_final = os.path.join(pasta_saida, nome_arquivo)
            if extensao in ('.jpg', '.jpeg'):
                fundo_branco = Image.new("RGBA", foto_final_rgba.size, (255, 255, 255, 255))
                foto_jpg = Image.alpha_composite(fundo_branco, foto_final_rgba).convert("RGB")
                foto_jpg.save(caminho_final, "JPEG", quality=95)
            else:
                foto_final_rgba.save(caminho_final, "PNG")
                
            print(f"  -> {nome_arquivo} | Posicionado em: {local_aplicado}")

if __name__ == "__main__":
    # Definição dos caminhos das pastas e arquivos
    PASTA_INPUT = "./fotos_originais_stampAdder"
    PASTA_OUTPUT = "./fotos_com_selo_stampAdder"
    CAMINHO_SELO = "./selo_gelado_stampAdder.png"
    
    # # --- DIAGNÓSTICO DE SÊNIOR ---
    # import os
    # print(f"📍 O Python está rodando dentro de: {os.getcwd()}")
    # print(f"📁 Caminho completo da pasta procurada: {os.path.abspath(PASTA_INPUT)}")
    
    # if os.path.exists(PASTA_INPUT):
    #     print(f"🗂️ Arquivos encontrados nessa pasta: {os.listdir(PASTA_INPUT)}")
    # else:
    #     print("❌ A pasta 'fotos_originais' NÃO EXISTE nesse caminho!")
    # print("-" * 50)
    # # -----------------------------
    
    # Execução do pipeline
    aplicar_selo_inteligente(PASTA_INPUT, PASTA_OUTPUT, CAMINHO_SELO, opacidade=0.9)
