import fitz
import re
import os
import time
from sklearn.cluster import KMeans
import numpy as np
import pandas as pd

# Detect column layout only on the penultimate page of the document
def detect_columns(pdf_path):
    doc = fitz.open(pdf_path)
    # Use penultimate page for detection
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        blocks = page.get_text("blocks")
        # Group blocks by their x-coordinates (left edge)
        left_edges = [block[0] for block in blocks if block[4].strip()]
        right_edges = [block[2] for block in blocks if block[4].strip()]
        width = page.rect.width

        # Count clusters of left edges (columns)
# ...existing code...
        # Count clusters of left edges (columns)
        if len(left_edges) > 2:
            X = np.array(left_edges).reshape(-1, 1)
            inertia = []
            centers = []
            labels = []
            for k in [1, 2]:
                kmeans = KMeans(n_clusters=k, n_init=10).fit(X)
                inertia.append(kmeans.inertia_)
                centers.append(kmeans.cluster_centers_)
                labels.append(kmeans.labels_)
            # Improved decision logic
            
            if inertia[0] / inertia[1] > 2.5:
                # Check distance between centers
                dist = abs(centers[1][0][0] - centers[1][1][0])
                # Check that both clusters have enough blocks
                counts = np.bincount(labels[1])
                if dist > 0.3 * width and min(counts) > 2:
                    print(f"Page {page_num + 1}: 2 columns")
                else:
                    print(f"Page {page_num + 1}: 1 column")
            else:
                print(f"Page {page_num + 1}: 1 column")
        else:
            print(f"Page {page_num + 1}: 1 column")
# ...existing code...
    doc.close()

def is_two_column(doc):
    mid_page_num = len(doc) // 2
    page = doc[mid_page_num]
    blocks = page.get_text("blocks")
    left_edges = [block[0] for block in blocks if block[4].strip()]
    width = page.rect.width
    
    if len(left_edges) > 2:
        X = np.array(left_edges).reshape(-1, 1)
        inertia = []
        centers = []
        labels = []
        for k in [1, 2]:
            kmeans = KMeans(n_clusters=k, n_init=10).fit(X)
            inertia.append(kmeans.inertia_)
            centers.append(kmeans.cluster_centers_)
            labels.append(kmeans.labels_)
        if inertia[1] == 0:
            return False
        if inertia[0] / inertia[1] > 2.5:
            dist = abs(centers[1][0][0] - centers[1][1][0])
            counts = np.bincount(labels[1])
            if dist > 0.3 * width and min(counts) > 2:
                return True
        return False

  



def extract_text_two_columns(doc):
    full_text = ""

    for page in doc:
        rect = page.rect
        mid_x = rect.width / 2 ## Calculamos el punto medio de la página

        # Dividimos la página en dos columnas
        left_rect = fitz.Rect(rect.x0, rect.y0, mid_x, rect.y1) #del extremo izquierdo al punto medio
        right_rect = fitz.Rect(mid_x, rect.y0, rect.x1, rect.y1)# del punto medio al extremo derecho

        left_text = page.get_textbox(left_rect) ## Obtenemos el texto de la columna izquierda
        right_text = page.get_textbox(right_rect) ## obtenemos el texto de la columna derecha

        # Concatenamos respetando el orden de lectura
        full_text += left_text + "\n" + right_text + "\n"
    return full_text

def extract_text_one_column(doc):
    full_text = ""
    for page in doc:
        full_text += page.get_text() + "\n"  # Extraemos todo el texto de la página
    return full_text

def cover_page(doc):
    # Check if the first page is a cover page
    first_page = doc[0]
    text = first_page.get_text()
    # Simple heuristic: if the first page has a lot of text, it's likely not a cover page
    if len(text.strip().split()) < 150:
        return True
    return False


def extract_text(pdf_path):
    doc = fitz.open(pdf_path) 
    if cover_page(doc):
        doc = doc[1:]### lo transformo a lista
        if is_two_column(doc):
            full_text = extract_text_two_columns(doc)
        else:
            full_text = extract_text_one_column(doc)
    else:
        doc = doc[0:] ## lo transformo a lista
        if is_two_column(doc):
            full_text = extract_text_two_columns(doc)
        else:
            full_text = extract_text_one_column(doc)
    return full_text




def remove_references(text):
    # Matches lines like "REFERENCES", "References and Notes", "BIBLIOGRAPHY", etc., case-insensitive
    ack_pattern = r"\n\s*(Acknowledg(e)?ments?|Thanks|Funding|Grant Support|Financial Support|Author Contributions|Conflicts? of Interest)\s*\n" ## para el resto de la "basura"
    ref_pattern = r"\n\s*(References?|Bibliography|Works Cited|Literature Cited|Citations|Sources)(?:\s+and\s+\w+)?\s*\n" ##expresión regular para detectar referencias
    ### \s* permite que entre el salto de línea y la palabra haya cero o más espacios o tabulaciones
    ### (?:\s+and\s+\w+)? esta parte interpreta que puede haber una palabra como "and" seguida de otra palabra, pero no es obligatorio
    ack_match = re.search(ack_pattern, text, flags=re.IGNORECASE)
    ref_match = re.search(ref_pattern, text, flags=re.IGNORECASE)
    
    # Determinar el primer match (más cercano al inicio)
    positions = [m.start() for m in [ack_match, ref_match] if m]
    
    if positions:
        first_cut = min(positions)
        return text[:first_cut].strip()
    
    # Si no se encuentra ninguno, devolver el texto original
    return text

def export_to_txt(text, output_path):
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(text)

def process_pdf(pdf_path, output_folder):
    print(f"Procesando: {pdf_path}")

    filename = os.path.basename(pdf_path) 
    sinref_folder = os.path.join(output_folder, "sinref")
    
    if not os.path.exists(sinref_folder):
        os.makedirs(sinref_folder)

    raw_text = extract_text(pdf_path)
    cleaned_text = remove_references(raw_text)
    
    output_ref = os.path.join(output_folder, os.path.splitext(filename)[0] + ".txt")
    output_sinref = os.path.join(sinref_folder, os.path.splitext(filename)[0] + ".txt")
    
    export_to_txt(raw_text, output_ref)
    export_to_txt(cleaned_text, output_sinref)

    word_count_ref = len(raw_text.split())
    word_count_sinref = len(cleaned_text.split())

    print(f"Exportado con ref a: {output_folder} y sin ref a {output_sinref}")

    return (word_count_ref, word_count_sinref) ## devuelve una tupla que me va a servir para anotar la cantidad de palabras

    

def process_all_pdfs(input_folder, output_folder):
    if not os.path.exists(output_folder): ## creamos la carpeta de salida si no existe
        os.makedirs(output_folder)
    pdf_files = [f for f in os.listdir(input_folder) if f.lower().endswith(".pdf")] ## Filtramos los archivos PDF en la carpeta de entrada
    start_time = time.time()
    processed = 0
    df_exp = pd.DataFrame(columns=['file', 'n_words', 'n_words_sr', 'real', 'predict_txt', 'predict_txt_sr', 'repregunta', 'repregunta_sr', 'red_ventana', 'red_ventana_sr','tiempo','tiempo_sr'])
    for filename in pdf_files:
        input_pdf = os.path.join(input_folder, filename)
        nwords, nwords_sr = process_pdf(input_pdf, output_folder)
        if re.match(r'^\d+\.\d+', filename): ## detecta si esta procesando un seleccionado o un no seleccionado
            real = 0
        elif re.match(r'^\d+', filename):
            real = 1
        else: ## esta es una marca para ver si esta funcionando bien, debería encontrar todos los casos en lo anterior
            real = None                 
        df_exp = pd.concat([
        df_exp,
        pd.DataFrame([{
            'file': filename,
            'n_words': nwords,
            'n_words_sr': nwords_sr,
            'real': real,
            'predict_txt': '',
            'predict_txt_sr': '',
            'repregunta': '',
            'repregunta_sr': '',
            'red_ventana': '',
            'red_ventana_sr': '',
            'tiempo':'',
            'tiempo_sr':''
        }])
    ], ignore_index=True)
        processed += 1

    df_exp.to_csv(os.path.join(output_folder, f"{os.path.basename(output_folder)}.csv"), index=False) 
    elapsed = time.time() - start_time
    print(f"Procesados {processed} archivos PDF en {elapsed:.2f} segundos.")

process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N40_Rep1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N40_Rep1_txt")
process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N40_Rep2", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N40_Rep2_txt")
process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N40_Rep3", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N40_Rep3_txt")
process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N40_Rep4", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N40_Rep4_txt")
process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N40_Rep5", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N40_Rep5_txt")

#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N30_Rep1_1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N30_Rep1_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N30_Rep2_1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N30_Rep2_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N30_Rep3_1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N30_Rep3_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N30_Rep4_1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N30_Rep4_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N30_Rep5_1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N30_Rep5_txt")

#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N20_Rep1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N20_Rep1_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N20_Rep2", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N20_Rep2_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N20_Rep3", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N20_Rep3_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N20_Rep4", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N20_Rep4_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N20_Rep5", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N20_Rep5_txt")

#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N15_Rep1_1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N15_Rep1_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N15_Rep2_1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N15_Rep2_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N15_Rep3_1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N15_Rep3_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N15_Rep4_1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N15_Rep4_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N15_Rep5_1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N15_Rep5_txt")

#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N10_Rep1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N10_Rep1_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N10_Rep2", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N10_Rep2_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N10_Rep3", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N10_Rep3_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N10_Rep4", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N10_Rep4_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N10_Rep5", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N10_Rep5_txt")

#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N5_Rep1", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N5_Rep1_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N5_Rep2", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N5_Rep2_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N5_Rep3", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N5_Rep3_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N5_Rep4", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N5_Rep4_txt")
#process_all_pdfs(r"D:\ECO - IA\testeo_NBLM\I1_N5_Rep5", r"D:\ECO - IA\testeo_NBLM\experimentos_txt\I1_N5_Rep5_txt")
