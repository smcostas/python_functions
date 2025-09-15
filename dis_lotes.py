import sys
import os
import pandas as pd
import shutil
import time
# Agrega el directorio al sys.path para poder importar el módulo
sys.path.append(r"D:\ECO - IA\testeo_NBLM\caso de uso\lotes")

from pdf_to_txt import extract_text, remove_references
import glob


os.chdir(r'D:\ECO - IA\testeo_NBLM\caso de uso\lotes')

df = pd.read_csv('caso_de_uso.csv')
df = df.sort_values(by='file_name').reset_index(drop=True)

df.columns


'''
seleccionados_dir = r"D:\ECO - IA\testeo_NBLM\caso de uso\seleccionados"
no_seleccionados_dir = r"D:\ECO - IA\testeo_NBLM\caso de uso\no_seleccionados"

seleccionados_files = [os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(seleccionados_dir, "*.pdf"))]
no_seleccionados_files = [os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(no_seleccionados_dir, "*.pdf"))]

data = []
for fname in seleccionados_files:
    data.append({"file_name": fname, "true_label": 1, "predicted_label": ""})
for fname in no_seleccionados_files:
    data.append({"file_name": fname, "true_label": 0, "predicted_label": ""})

df = pd.DataFrame(data, columns=['file_name', 'true_label', 'predicted_label'])
df.head()
df.to_csv('caso_de_uso.csv', index=False)
'''


def create_batchs(df, pdf_folder, directory = os.getcwd(), batch_size = 50, files_column = 'file_name'):
    ''' Crea lotes (carpetas) de papers procesados (sin referencias) a partir de una lista (df) de papers
        y los pdfs en una carpeta (pdf_folder), a su vez crea los df correspondientes a cada lote.'''
    start_time = time.time()
    n_lotes = len(df) // batch_size + (1 if len(df) % batch_size > 0 else 0)
    for i in range(n_lotes):
        start = i * batch_size
        end = start + batch_size
        df_batch = df.iloc[start:end]
        df_batch['nwords'] = 0
        df_batch['nwords_sr'] = 0
        # Crear carpeta para el lote
        batch_folder = os.path.join(directory, f'lote_{i+1}')
        os.makedirs(batch_folder, exist_ok=True)
        
        # Guardar el DataFrame del lote
        
        # Copiar los PDFs correspondientes al lote
        processed_folder = os.path.join(batch_folder, 'processed_papers')
        os.makedirs(processed_folder, exist_ok=True)
        for _, row in df_batch.iterrows():
            pdf_file = row[files_column]
            src_path = os.path.join(pdf_folder, pdf_file + '.pdf')
            if os.path.exists(src_path):
                dest_path = os.path.join(batch_folder, pdf_file + '.pdf')
                shutil.copy2(src_path, dest_path)
                full_text = extract_text(src_path)
                cleaned_text = remove_references(full_text)
                df_batch.loc[row.name, 'nwords'] = len(full_text.split())
                df_batch.loc[row.name, 'nwords_sr'] = len(cleaned_text.split())
                with open(os.path.join(processed_folder, pdf_file + '.txt'), 'w', encoding='utf-8') as f:
                    f.write(cleaned_text)
            else:
                print(f"Archivo {pdf_file} no encontrado en {pdf_folder}")

        df_batch.to_csv(os.path.join(batch_folder, f'lote_{i+1}.csv'), index=False)
    diff_time = time.time() - start_time
    print(f"Se han creado {n_lotes} lotes en {directory} en {diff_time:0.2f} segundos.")

pdf_folder = r"D:\ECO - IA\testeo_NBLM\caso de uso\papers_total"
directory = r"D:\ECO - IA\testeo_NBLM\caso de uso\lotes"
create_batchs(df, pdf_folder, directory = directory, batch_size = 50, files_column= 'file_name')




full_text = extract_text(r"D:\ECO - IA\testeo_NBLM\caso de uso\no_seleccionados\2224_Encalada et al 2006.pdf")
cleaned_text = remove_references(full_text)
with open(os.path.join(r"D:\ECO - IA\testeo_NBLM\caso de uso\lotes\lote_4\processed_papers", "2224_Encalada et al 2006.txt"), 'w', encoding='utf-8') as f:
            f.write(cleaned_text)

len(cleaned_text.split())
len(full_text.split())