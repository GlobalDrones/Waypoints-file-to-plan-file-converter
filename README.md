
# Waypoints to Plan File Converter

Este script converte arquivos de missão do **Mission Planner** (formato `.waypoints`) para o formato `.plan`, utilizado pelo **QGroundControl**.

O **Mission Planner** salva missões pré-planejadas no formato `.waypoints`, que não é totalmente compatível com o padrão adotado pelo QGroundControl. Como resultado, ao alternar entre as duas estações de controle, waypoints e geofences podem ser perdidos.

Este conversor garante a compatibilidade, preservando:

-   Todos os **waypoints**
-   Geofences (incluindo múltiplos polígonos)
-   A posição inicial planejada (_Planned Home_)
    

### Funcionalidades
-   Interface gráfica para seleção do arquivo `.waypoints
-   Geração automática do arquivo `.plan` na mesma pasta onde o script foi executado
-   Suporte a múltiplas geofences
-   Preserva dados essenciais da missão
   
### Requisitos
-   Python 3.x
-   Bibliotecas: `tkinter` (inclusa na maioria das distribuições Python)
    

### Como usar
1.  Execute o script (`python3 MPmissionToQGCplan.py`)
2.  Uma janela será aberta para selecionar o arquivo `.waypoints`
3.  O arquivo `.plan` correspondente será gerado automaticamente
