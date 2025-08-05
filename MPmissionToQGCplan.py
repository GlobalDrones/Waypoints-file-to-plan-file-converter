import os
import re
import json
import tkinter as tk
from tkinter import filedialog

# Abre diálogo para seleção do arquivo
def choose_file():
    root = tk.Tk()
    root.withdraw()  # Oculta janela principal do Tkinter
    file_path = filedialog.askopenfilename(
        title="Selecione o arquivo de missão",
        filetypes=[("Mission Planner files", "*.waypoints"), ("All files", "*.*")]
    )
    return file_path

def get_output_path(input_file, new_extension=".plan"):
    base_name = os.path.splitext(os.path.basename(input_file))[0]
    output_file = base_name + new_extension
    output_path = os.path.join(os.getcwd(), output_file)  # <-- pasta onde script foi chamado
    return output_path

filename = choose_file()

if not filename:
    print("Nenhum arquivo selecionado. Encerrando.")
    exit(1)

with open(filename, "r") as file_input:
    content = file_input.read()

first_line = re.search(r".{3} .{3} .{3}", content)

# Separa linhas de waypoints
waypoint_lines = [
    line.strip()
    for line in content.splitlines()
    if len(line.strip()) >= 20 and not line.strip().startswith("#")
]

# Inicializa listas
items = []
polygon_points = []
cur_fence_expected_vertices = 0
cur_fence_collected_vertices = 0
current_fence = []
planned_home = None

# Processa cada linha de waypoint
for wp in waypoint_lines:
    parts = wp.split('\t')
    if len(parts) < 12:
        continue

    index = int(parts[0])
    current_wp = int(parts[1])
    coord_frame = int(parts[2])
    command = int(parts[3])
    param1 = float(parts[4])
    param2 = float(parts[5])
    param3 = float(parts[6])
    param4 = float(parts[7])
    lat = float(parts[8])
    lon = float(parts[9])
    alt = float(parts[10])
    autocontinue = bool(int(parts[11]))

    # Geofence (polígono) - comando 5001
    if command == 5001:
        if cur_fence_expected_vertices == 0:
            cur_fence_expected_vertices = int(param1)
            cur_fence_collected_vertices = 0
            current_fence = []

        current_fence.append([lat, lon])
        cur_fence_collected_vertices += 1

        if cur_fence_collected_vertices == cur_fence_expected_vertices:
            polygon_points.append(current_fence)
            cur_fence_expected_vertices = 0
            cur_fence_collected_vertices = 0
            current_fence = []

        continue  # não adiciona como item normal

    # Planned home (waypoint atual = 1)
    if current_wp == 1 and planned_home is None:
        planned_home = [lat, lon, None]

    # Waypoint normal
    item = {
        "AMSLAltAboveTerrain": None,
        "Altitude": alt,
        "AltitudeMode": 1,
        "autoContinue": autocontinue,
        "command": command,
        "doJumpId": index,
        "frame": coord_frame,
        "params": [param1, param2, param3, param4, lat, lon, alt],
        "type": "SimpleItem"
    }
    items.append(item)

# Constrói seção geoFence se houver polígonos
geo_fence = {
    "circles": [],
    "polygons": [],
    "version": 2
}

if polygon_points:
    for fence in polygon_points:
        geo_fence["polygons"].append({
            "inclusion": True,
            "polygon": fence,
            "version": 1
        })

# Monta estrutura final do plano
plan = {
    "fileType": "Plan",
    "groundStation": "QGroundControl",
    "mission": {
        "cruiseSpeed": 15,
        "firmwareType": 12,
        "globalPlanAltitudeMode": 0,
        "hoverSpeed": 5,
        "items": items,
        "plannedHomePosition": planned_home if planned_home else [0, 0, None],
        "vehicleType": 2,
        "version": 2
    },
    "geoFence": geo_fence,
    "rallyPoints": {
        "points": [],
        "version": 2
    },
    "version": 1
}

# Salva arquivo .plan na pasta onde o script foi chamado
output_filename = get_output_path(filename, ".plan")
with open(output_filename, "w") as file_output:
    json.dump(plan, file_output, indent=4)

print(f"Arquivo '{output_filename}' gerado com sucesso.")
