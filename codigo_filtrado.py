import os
import pandas as pd
import random
import numpy as np
import shutil

#random.randint(1, 5)
os.chdir("D:/ECO - IA/testeo_NBLM")

i_data = pd.read_csv("papers_seleccionados_pedro.csv")
i_data_ns = pd.read_csv("papers_basura.csv")

i_data.size_kb.describe()
i_data_ns.describe()
q25 = i_data['size_kb'].quantile(0.25)
q75 = i_data['size_kb'].quantile(0.75)
filtered_data = i_data[(i_data['size_kb'] >= q25) & (i_data['size_kb'] <= q75)]
filtered_data_ns = i_data_ns[(i_data_ns['size_kb'] >= q25) & (i_data_ns['size_kb'] <= q75)]

filtered_data_ns.info()
filtered_data.info()
### funcion para obtener n trabajos aleatorios

def get_random_rows(df, n, seed=None):
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)
    return df.sample(n=n, random_state=seed)

def copy_selected_files(file_names, source_folder, dest_folder):
    if not os.path.exists(dest_folder):
        os.makedirs(dest_folder)
    for file_name in file_names:
        src_path = os.path.join(source_folder, file_name)
        dst_path = os.path.join(dest_folder, file_name)
        if os.path.exists(src_path):
            shutil.copy2(src_path, dst_path)
        else:
            print(f"Archivo no encontrado: {src_path}")

def experiment_df(random_rows, random_rows_ns):
    df_exp = pd.DataFrame(columns=['file', 'size', 'real', 'predict', 'repregunta'])
    for name, size in zip(random_rows['file_name'], random_rows['size_kb']):
        df_exp = pd.concat([
        df_exp,
        pd.DataFrame([{
            'file': name,
            'size': size,
            'real': 1,
            'predict': '',
            'repregunta': ''
        }])
    ], ignore_index=True)
    for name, size in zip(random_rows_ns['file_name'], random_rows_ns['size_kb']):
        df_exp = pd.concat([
        df_exp,
        pd.DataFrame([{
            'file': name,
            'size': size,
            'real': 0,
            'predict': '',
            'repregunta': ''
        }])
    ], ignore_index=True)
    return df_exp

def experiment(n, df_s, df_ns,  source_folder_s, source_folder_ns, dest_folder, prop=[0.6,0.4]):
   
    n_s = int(prop[0] * n)  # Número de archivos seleccionados
    n_ns = int(prop[1] * n)  # Número de archivos no seleccionados
    print(f"Seleccionando {n_s} archivos seleccionados y {n_ns} archivos no seleccionados.")
    random_rows_s = get_random_rows(df_s, n_s) 
    random_rows_ns = get_random_rows(df_ns, n_ns)
    df_exp = experiment_df(random_rows_s, random_rows_ns)
    copy_selected_files(random_rows_s['file_name'].tolist(), source_folder_s, dest_folder)
    copy_selected_files(random_rows_ns['file_name'].tolist(), source_folder_ns, dest_folder)
    # Exportar df_exp con el mismo nombre que la carpeta creada
    df_exp.to_csv(os.path.join(dest_folder, f"{os.path.basename(dest_folder)}.csv"), index=False)
    return df_exp


def reproducibilidad(n, df_s, df_ns,source_folder_s, source_folder_ns, dest_folder, reprod=5, prop=[0.5,0.5], seed=8):

    n_s = int(prop[0] * n)  # Número de archivos seleccionados
    n_ns = int(prop[1] * n)  # Número de archivos no seleccionados
    print(f"Seleccionando {n_s} archivos seleccionados y {n_ns} archivos no seleccionados.")
    random_rows_s = get_random_rows(df_s, n_s, seed=seed) 
    random_rows_ns = get_random_rows(df_ns, n_ns, seed=seed)
    df_exp = experiment_df(random_rows_s, random_rows_ns)
    copy_selected_files(random_rows_s['file_name'].tolist(), source_folder_s, dest_folder)
    copy_selected_files(random_rows_ns['file_name'].tolist(), source_folder_ns, dest_folder)
    # Exportar df_exp con el mismo nombre que la carpeta creada
    for r in range(1, reprod + 1):
        df_exp.to_csv(os.path.join(dest_folder, f"{os.path.basename(dest_folder)}_{r}.csv"), index=False)



reproducibilidad(50, filtered_data, filtered_data_ns, 'papers seleccionados de pedro','Articulos_Basura', '4060_I1_N50_Rep1', prop=[0.4,0.6])