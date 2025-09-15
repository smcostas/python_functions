
############################# funcion txt + tka con folder tka #########################
import os
import shutil
import pandas as pd
import time

def generar_carpeta_txt_y_tka(pdf_folder,
                               txt_basura_folder,
                               txt_seleccionados_folder,
                               dest_root,
                               txt_folder_tka):
    """
    Genera carpeta *_txt a partir de los PDFs de pdf_folder:
    1. Copia los TXT completos desde basura/seleccionados.
    2. Copia los TXT TKA ya preparados desde txt_folder_tka.
    3. Genera un CSV con n_words_sr y n_words_tka.
    NO procesa XML: usa directamente los archivos en txt_folder_tka.
    """

    # carpeta destino
    dest_folder_name = os.path.basename(pdf_folder) + "_tka"
    dest_folder = os.path.join(dest_root, dest_folder_name)
    tka_folder = os.path.join(dest_folder, "tka")

    if os.path.exists(dest_folder):
        shutil.rmtree(dest_folder)
    os.makedirs(dest_folder, exist_ok=True)
    os.makedirs(tka_folder, exist_ok=True)

    # Columnas del csv
    columns = ['file', 'n_words_sr', 'n_words_tka',
               'real', 'predict_tka', 'repregunta_tka',
               'red_ventana_tka', 'tiempo_tka',
               'predict_sr', 'repregunta_sr',
               'red_ventana_sr', 'tiempo_sr']
    df_exp = pd.DataFrame(columns=columns)

    pdf_files = [f for f in os.listdir(pdf_folder) if f.lower().endswith(".pdf")]

    def contar_palabras(texto):
        return len(texto.split())

    start_time = time.time()
    not_found_txt = []
    not_found_tka = []
    processed = 0

    for pdf_file in pdf_files:
        base = os.path.splitext(pdf_file)[0]
        txt_name = base + ".txt"

        # Buscar TXT original y determinar real
        origen_txt = None
        real = None
        if os.path.exists(os.path.join(txt_seleccionados_folder, txt_name)):
            origen_txt = os.path.join(txt_seleccionados_folder, txt_name)
            real = 1
        elif os.path.exists(os.path.join(txt_basura_folder, txt_name)):
            origen_txt = os.path.join(txt_basura_folder, txt_name)
            real = 0

        # Buscar TKA ya generado
        origen_tka = os.path.join(txt_folder_tka, txt_name)

        if origen_txt is None:
            not_found_txt.append(txt_name)
            continue
        if not os.path.exists(origen_tka):
            not_found_tka.append(txt_name)
            continue

        # Copiar TXT original
        shutil.copy2(origen_txt, os.path.join(dest_folder, txt_name))

        # Copiar TKA
        shutil.copy2(origen_tka, os.path.join(tka_folder, txt_name))

        # Contar palabras
        with open(origen_txt, "r", encoding="utf-8", errors="ignore") as f:
            texto_sr = f.read()
        n_words_sr = contar_palabras(texto_sr)

        with open(origen_tka, "r", encoding="utf-8", errors="ignore") as f:
            texto_tka = f.read()
        n_words_tka = contar_palabras(texto_tka)

        # Agregar fila al dataframe , por el momento solo tka 
        df_exp = pd.concat([df_exp, pd.DataFrame([{
            'file': pdf_file,
            'n_words_sr': n_words_sr,
            'n_words_tka': n_words_tka,
            'real': real,
            'predict_tka': '',
            'repregunta_tka': '',
            'red_ventana_tka': '',
            'tiempo_tka': '',
            'predict_sr': '',
            'repregunta_sr': '',
            'red_ventana_sr': '',
            'tiempo_sr': ''
            
        }])], ignore_index=True)
        processed += 1

    # Guardar CSV
    csv_path = os.path.join(dest_folder, dest_folder_name + ".csv")
    df_exp.to_csv(csv_path, index=False)

    elapsed = time.time() - start_time
    print(f"\nProcesados {processed} archivos en {elapsed:.2f} s.")
    if not_found_txt:
        print("\nTXT originales no encontrados:")
        for nf in not_found_txt:
            print(" -", nf)
    if not_found_tka:
        print("\nTKA no encontrados:")
        for nf in not_found_tka:
            print(" -", nf)

    print(f"\nCarpeta tka generada: {tka_folder}")
    print(f"CSV final: {csv_path}")


pdf_folder = r"D:\ECO - IA\testeo_NBLM\I1_N40_Rep5" #Copiar carpeta de pdfs
txt_basura_folder = r"D:\ECO - IA\testeo_NBLM\experimento_tka\Articulos_Basura_txt"
txt_seleccionados_folder = r"D:\ECO - IA\testeo_NBLM\experimento_tka\Articulos_seleccionados_txt"
dest_root = r"D:\ECO - IA\testeo_NBLM\experimento_tka"
txt_folder_tka = r"D:\ECO - IA\testeo_NBLM\experimento_tka\TEI_TKA"
#===================================================================
generar_carpeta_txt_y_tka(pdf_folder,
                           txt_basura_folder,
                           txt_seleccionados_folder,
                           dest_root,
                           txt_folder_tka)



pdf_files = [f for f in os.listdir(pdf_folder) if f.lower().endswith(".pdf")]


for pdf_file in pdf_files:
        base = os.path.splitext(pdf_file)[0]
        txt_name = base + ".txt"
        print(txt_name)