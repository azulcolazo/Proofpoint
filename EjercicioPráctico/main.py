from episode import Episode
from datetime import datetime
import re

# carga de datos desde archivo CSV
def load_list():
    input_list = []
    with open("../episode_list.csv") as file: # colocar el path correcto del archivo CSV inicial (input)
        for line in file.readlines():
            line = line.strip()
            data = line.split(",")
            ep = Episode(data[0], data[1], data[2], data[3], data[4])
            input_list.append(ep)
    return input_list

# validación de series_number y episode_number
def valid_number(num):
    try:
        return int(num) > 0
    except (ValueError, TypeError):
        return False
    
# validación de air_date
def valid_date(air_date):
    try:
        datetime.strptime(air_date, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False
    
# limpieza de texto (series_name y episode_title)
def clean_text(text):
    text = text.strip() # elimina espacios al inicio y al final
    text = " ".join(text.split()) # reemplaza multiples espacios por uno solo
    text = text.title() # convierte a mayuscula la primera letra de cada palabra
    text = re.sub(r"[^a-zA-Z0-9 '\-.:!?]", '', text) # elimina caracteres especiales (todos los que no están en la lista)
    return text


def normalize (list):
    tot_discarded = 0
    tot_corrected = 0

    for ep in list[:]:
        ep_corrected = False

        if not ep.series_name:
            tot_discarded += 1
            list.remove(ep)
            continue
        ep.series_name = clean_text(ep.series_name)
        if not valid_number(ep.season_num):
            ep.season_num = 0
            tot_corrected += 1
            ep_corrected = True
        else:
            ep.season_num = int(ep.season_num)

        if not valid_number(ep.episode_num):
            ep.episode_num = 0
            if not ep_corrected:
                tot_corrected += 1
                ep_corrected = True
        else:
            ep.episode_num = int(ep.episode_num)

        if not ep.episode_title:
            ep.episode_title = "Untitled Episode"
            if not ep_corrected:
                tot_corrected += 1
                ep_corrected = True
        ep.episode_title = clean_text(ep.episode_title)
            
        if not valid_date(ep.air_date):
            ep.air_date = "Unknown"
            if not ep_corrected:
                tot_corrected += 1
                ep_corrected = True
        
        if ep.episode_num == 0 and ep.episode_title == "Untitled Episode" and ep.air_date == "Unknown":
            tot_discarded += 1
            list.remove(ep)

    return tot_corrected, tot_discarded

# definicion del mejor repgistro ante duplicaciones
def best_record(e1, e2):
    # prioridad 1
    if e1.air_date != "Unknown" and e2.air_date == "Unknown":
        return e1
    elif e1.air_date == "Unknown" and e2.air_date != "Unknown":
        return e2
    
    #prioridad 2
    elif e1.episode_title != "Untitled Episode" and e2.episode_title == "Untitled Episode":
        return e1
    elif e1.episode_title == "Untitled Episode" and e2.episode_title != "Untitled Episode":
        return e2
    
    #prioridad 3
    elif e1.season_num > 0 and e1.episode_num > 0 and (e2.season_num == 0 or e2.episode_num == 0):
        return e1
    elif (e1.season_num == 0 or e1.episode_num == 0) and (e2.season_num > 0 and e2.episode_num > 0):
        return e2
    
    # empate
    else:
        return e1

# eliminación de duplicados
def eliminate_duplicates(list):
    tot_duplicates = 0
    for i in range(len(list)):
        j = i + 1
        while j < len(list):
            if list[i] == list[j]:
                best = best_record(list[i], list[j])
                if best == list[i]:
                    list.pop(j)
                else:
                    list.pop(i)
                tot_duplicates += 1
            else:
                j += 1
    return tot_duplicates

# generacion de CSV limpio, normalizado y sin duplicados
def generate_cleaned_catalog(list):
    with open("episodes_clean.csv", "w") as file:
        file.write("SeriesName,SeasonNumber,EpisodeNumber,EpisodeTitle,AirDate\n")
        for ep in list:
            line = f"{ep.series_name},{ep.season_num},{ep.episode_num},{ep.episode_title},{ep.air_date}\n"
            file.write(line)

# generacion del repprte con metricas y explicacion de la metodologia utilizada para la normalización y eliminación de duplicados
def generate_report(tot_corrected, tot_discarded, tot_duplicates, total_input, total_output):
    with open("report.md", "w") as file:
        file.write(f"Total input records: {total_input}\n\n")
        file.write(f"Total output records: {total_output}\n\n")
        file.write(f"Number of discarded entries: {tot_discarded}\n\n")
        file.write(f"Number of corrected entries: {tot_corrected}\n\n")
        file.write(f"Number of duplicates detected: {tot_duplicates}\n\n")

        file.write("After normalizing every record, a comparison is made between an episode and every other episode in the list. This comparison is implemented through the Episode object's attributes and its __eq__ method. There are three situations that determine that two episodes are duplicates:\n\n" \
            "1- The series name, season number and episode number are the same for both episodes.\n\n" \
            "2- The series name, episode number and episode title are the same, but the season number is zero (0) after de normalization.\n\n" \
            "3- The series name, season number and episode title are the same, but the episode number is zero (0) after de normalization.\n\n" \
            "When two episodes are detected as duplicates, the 'best' record is kept. Wich one is the best is determined by a series of priority rules:\n\n"
            "1- The episode with a valid air date is preferred over the one with an unknown air date.\n\n"
            "2- The episode with a known episode title is preferred over the one with an 'Untitled Episode' title.\n\n"
            "3- The episode with valid season and episode numbers is preferred over the one with zero (0) in either of those fields.\n\n"
            "4- If there is still a tie after applying the previous rules, the first episode is kept and the second one is discarded.\n")
        

def main():
    input_list = load_list()
    total_input = len(input_list)

    tot_corrected, tot_discarded = normalize(input_list)

    tot_duplicates = eliminate_duplicates(input_list)

    total_output = len(input_list)

    generate_cleaned_catalog(input_list)
    generate_report(tot_corrected, tot_discarded, tot_duplicates, total_input, total_output)

    
if __name__ == "__main__":
    main()

# para correr el programa, ubicarse en la carpeta "EjercicioPráctico" y ejecutar el comando "python main.py" en la terminal. 