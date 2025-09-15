import os
import shutil
import pandas as pd
from pathlib import Path
import numpy as np


def create_lotes_N(carpeta_selec, N, iteracion, path_iteraciones):
    """
    Divide los archivos .txt en lotes de tamaño N dentro de la carpeta seleccionada.
    Cada lote se guarda en subcarpetas: 'Lote_1', 'Lote_2', etc.
    Retorna la lista de carpetas creadas.
    """
    # Listamos los .txt
    carpeta_iter = os.path.join(path_iteraciones, f"Iteracion_{iteracion}_N{N}")
    os.makedirs(carpeta_iter, exist_ok=True)
    archivos = sorted([f for f in os.listdir(carpeta_selec) if f.endswith(".txt")])
    total_archivos = len(archivos)

    if total_archivos == 0:
        print(f"[!] No se encontraron archivos en: {carpeta_selec}")
        return []

    # Creamos lotes
    #np.random.shuffle(archivos) ### mezclamos los archivos
    carpetas_lotes = []
    for i in range(0, total_archivos, N):
        lote = archivos[i:i + N]
        nombre_lote = os.path.join(carpeta_iter, f"Lote_{(i//N)+1}")
        os.makedirs(nombre_lote, exist_ok=True)
        carpetas_lotes.append(nombre_lote)
        for archivo in lote:
            shutil.copy(os.path.join(carpeta_selec, archivo), os.path.join(nombre_lote, archivo))

    print(f"[OK] Se prepararon {len(carpetas_lotes)} lotes de {N} archivos para NLM")
    return carpetas_lotes


carpeta_selec = r"D:\ECO - IA\testeo_NBLM\caso de uso\lotes\prompt8_nuevoprompt\Iteracion_1_N30\Seleccionados_1"
N = 20
iteracion = 2
path_iteraciones = r"D:\ECO - IA\testeo_NBLM\caso de uso\lotes\prompt8_nuevoprompt"

create_lotes_N(carpeta_selec, N, iteracion, path_iteraciones)


def completar_reagrupar(output, carpeta_lote, iteracion, path_all_csv, path_results):
    """
    Completa el archivo all.csv con predict_label_X para esta iteración,
    mueve los archivos a Seleccionados_X o No_Seleccionados según corresponda.
    
    Parámetros:

    """
    # Respuesta del modelo
    df = pd.DataFrame(list(output.items()), columns=["file_name", "predicted_label"])
    df["file_name"] = df["file_name"].str.replace(".txt", "", regex=False)
    archivos_lote = [f.replace(".txt", "") for f in os.listdir(carpeta_lote) if f.endswith(".txt")]
    for file_name in df['file_name']:
        if file_name not in archivos_lote:
            raise ValueError(f"El archivo {file_name}.txt no existe en la carpeta del lote. cheackea la resupuesta o cambie de lote")
    
    # Cargar CSV general
    all_df = pd.read_csv(path_all_csv)

    ## definimos cual va a ser la columna de esta iteración
    col_predict = f"predict_label_{iteracion}"
    # Carpetas de salida
    carpeta_selec = os.path.join(path_results, f"Seleccionados_{iteracion}")
    carpeta_no_selec = os.path.join(os.path.dirname(path_results), "No_Seleccionados")
    # Listar archivos en carpeta_selec y carpeta_no_selec sin la extensión .txt
    os.makedirs(carpeta_selec, exist_ok=True)
    os.makedirs(carpeta_no_selec, exist_ok=True)

    archivos_selec = [os.path.splitext(f)[0] for f in os.listdir(carpeta_selec) if f.endswith(".txt")]
    archivos_no_selec = [os.path.splitext(f)[0] for f in os.listdir(carpeta_no_selec) if f.endswith(".txt")]
    lista_archivos = archivos_selec + archivos_no_selec
    lista_archivos = [archivo.replace(".txt", "") for archivo in lista_archivos]

    if df["file_name"].isin(lista_archivos).all():
        raise ValueError("Este lote ya fue procesado o te equivocaste de iteración")

    # Procesamos cada archivo del lote
    archivos_lote = [f for f in os.listdir(carpeta_lote) if f.endswith(".txt")]

    for archivo in archivos_lote:
        filename = archivo.replace(".txt", "")
        try:
            # Buscamos la predicción en la respuesta del modelo
            pred = df.loc[df["file_name"] == filename, "predicted_label"].values
            if len(pred) == 0:
                # No hay respuesta → NA
                pred_val = np.nan
            else:
                pred_val = pred[0]

            # Actualizamos CSV y movemos archivos según predicción
            if pred_val == 1:
                destino = carpeta_selec
            elif pred_val == 0:
                destino = carpeta_no_selec
            else: # pred_val es np.NaN
                destino = carpeta_selec

            # Actualizar CSV
            if col_predict not in all_df.columns:
                all_df[col_predict] = ""
            
            all_df.loc[all_df["file_name"] == filename, col_predict] = pred_val

            # Mover archivo
            shutil.copy(os.path.join(carpeta_lote, archivo), os.path.join(destino, archivo))

        except Exception as e:
            print(f"[WARN] No se pudo procesar {archivo}: {e}")
            # Archivo sin respuesta → lo mandamos a Seleccionados con NA
            all_df.loc[all_df["file_name"] == filename, col_predict] = np.nan
            shutil.copy(os.path.join(carpeta_lote, archivo), os.path.join(carpeta_selec, archivo))
    
    if f"predict_label_{iteracion-1}" in all_df.columns:
        all_df.loc[all_df[f"predict_label_{iteracion-1}"] == 0, col_predict] = 0
        # Copiar valores de la iteración anterior para los np.nan en col_predict
        # Solo actualizar filas que coincidan con archivos_lote (sin .txt)
        archivos_lote_sin_ext = [os.path.splitext(f)[0] for f in archivos_lote]
        mask_nan = all_df[col_predict].isna()
        mask_prev_exists = all_df[f"predict_label_{iteracion-1}"].notna()
        mask_archivos_lote = all_df["file_name"].isin(archivos_lote_sin_ext)
        all_df.loc[mask_nan & mask_prev_exists & mask_archivos_lote, col_predict] = all_df.loc[mask_nan & mask_prev_exists & mask_archivos_lote, f"predict_label_{iteracion-1}"]
        mask_prev_1 = all_df[f"predict_label_{iteracion-1}"] == 1
        cond1 = (all_df.loc[mask_prev_1, col_predict] == all_df.loc[mask_prev_1, f"predict_label_{iteracion-1}"]).all()
        cond2 = (all_df[col_predict].isna().sum())
        if cond1 and cond2:
            print("convergencia total, no será necesario otra iteración")
        else:
            print("no hay convergencia total, será necesario otra iteración")
    # Guardamos CSV actualizado
    
    all_df.to_csv(path_all_csv, index=False)
    print(f"[OK] Iteración {iteracion} completada → {len(archivos_lote)} archivos procesados.")
    print(f"[INFO] Seleccionados_{iteracion}: {len(os.listdir(carpeta_selec))}")
    print(f"[INFO] No_Seleccionados: {len(os.listdir(carpeta_no_selec))}")


output ={
  "886_Piao et al. 2015.txt": 1,
  "896_Dalton et al. 2013.txt": 1,
  "917_Barbraud et al. 2012.txt": 1,
  "929_Craigie et al 2010.txt": 1,
  "930_Lindenmayer et al. 2018.txt": 0,
  "939_Liu et al. 2011.txt": 1,
  "949_Wu et al. 2014.txt": 1,
  "960_Cowburn et al. 2018.txt": 1,
  "967_Shuai et al 2016.txt": 1,
  "993_Scheffler 2005.txt": 0
}

lote = r"D:\ECO - IA\testeo_NBLM\caso de uso\lotes\prompt8_nuevoprompt\Iteracion_2_N20\Lote_11"
csv_path = r"D:\ECO - IA\testeo_NBLM\caso de uso\lotes\prompt8_nuevoprompt\caso_de_uso.csv"
path_results = r"D:\ECO - IA\testeo_NBLM\caso de uso\lotes\prompt8_nuevoprompt\Iteracion_2_N20"


completar_reagrupar(output, lote, 2, csv_path, path_results)    



