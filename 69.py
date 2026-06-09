import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import streamlit as st

# 1. Configuración de datos iniciales
ciudades_lista = ["Lima", "Piura", "Chiclayo", "Trujillo", "Iquitos", "Cusco", "Puerto Maldonado", "Juliaca", "Arequipa"]
posiciones = {
    "Lima": (0, 0), "Piura": (-1.5, 4), "Chiclayo": (-1.2, 3), "Trujillo": (-1, 2),
    "Iquitos": (2, 5), "Cusco": (3, -1.5), "Puerto Maldonado": (5, -1), "Juliaca": (4, -3), "Arequipa": (2.5, -4)
}

# Matriz de adyacencia optimizada (Se incorporan las conexiones del Sur sugeridas por tu partner)
M = np.array([
    [0, 1, 1, 1, 1, 1, 0, 1, 1], #Lima
    [1, 0, 1, 1, 0, 0, 0, 0, 0], #Piura
    [1, 1, 0, 1, 0, 0, 0, 0, 0], #Chiclayo
    [1, 1, 1, 0, 0, 0, 0, 0, 0], #Trujillo
    [1, 0, 0, 0, 0, 0, 0, 0, 0], #Iquitos
    [1, 0, 0, 0, 0, 0, 1, 1, 1], #Cusco (Conecta con PM, Juliaca y Arequipa)
    [0, 0, 0, 0, 0, 1, 0, 1, 0], #PuertoMaldonado (Conecta con Cusco y Juliaca)
    [1, 0, 0, 0, 0, 1, 1, 0, 1], #Juliaca (Conecta con Lima, Cusco, PM y Arequipa)
    [1, 0, 0, 0, 0, 1, 0, 1, 0]  #Arequipa (Conecta con Lima, Cusco y Juliaca)
])

M2 = np.linalg.matrix_power(M, 2)
M3 = np.linalg.matrix_power(M, 3)

colores_dict = {"Azul": "blue", "Rojo": "red", "Verde": "green"}

if "opciones" not in st.session_state:
    st.session_state.opciones = None
if "usando_respaldo" not in st.session_state:
    st.session_state.usando_respaldo = False

st.title("✈️ Simulador de Vuelos ")
st.markdown("Encuentra rutas entre ciudades del Perú .")

st.sidebar.header("Selecciona tu vuelo")
origen = st.sidebar.selectbox("Ciudad de origen", ciudades_lista, index=1)  # Piura
destino = st.sidebar.selectbox("Ciudad de destino", ciudades_lista, index=4) # Iquitos
color_nombre = st.sidebar.radio("Color de la ruta", ["Azul", "Rojo", "Verde"])
buscar = st.sidebar.button("Buscar rutas")

# Problema 3 Solucionado — Mapa estático inicial de la Red Aeronáutica completa
st.subheader("Mapa de la Red Aeronáutica Disponible")
G_completo = nx.DiGraph()
G_completo.add_nodes_from(ciudades_lista)
fig0, ax0 = plt.subplots(figsize=(8, 5))
nx.draw_networkx_nodes(G_completo, posiciones, node_color="#AAAAAA", node_size=400, ax=ax0)
nx.draw_networkx_labels(G_completo, posiciones, font_size=8, font_weight="bold", ax=ax0)
ax0.set_title("Nodos de la Red (Estructura Base)")
ax0.grid(True, linestyle='--', alpha=0.3)
st.pyplot(fig0)
plt.close(fig0)

# Cálculo de distancia estándar para ordenar opciones
def distancia(c1, c2):
    x1, y1 = posiciones[c1]
    x2, y2 = posiciones[c2]
    return ((x2 - x1)**2 + (y2 - y1)**2) ** 0.5

# Problema 2 Solucionado — Filtro Avanzado basado en el Coseno del Ángulo (Sugerido por tu partner)
def es_avance_valido(punto_origen, punto_escala, punto_destino):
    o = np.array(posiciones[punto_origen])
    e = np.array(posiciones[punto_escala])
    d = np.array(posiciones[punto_destino])
    
    vector_hacia_escala = e - o
    vector_escala_destino = d - e
    
    producto_punto = np.dot(vector_hacia_escala, vector_escala_destino)
    magnitud = np.linalg.norm(vector_hacia_escala) * np.linalg.norm(vector_escala_destino)
    
    if magnitud == 0:
        return False
        
    cos_angulo = producto_punto / magnitud
    # Permite ligeras curvas y desvíos técnicos (> -0.2), barriendo únicamente retrocesos directos en U
    return cos_angulo > -0.2

if buscar:
    u = ciudades_lista.index(origen)
    v = ciudades_lista.index(destino)

    if u == v:
        st.warning("El origen y destino son la misma ciudad.")
        st.session_state.opciones = None
        st.session_state.usando_respaldo = False
    else:
        opciones_vectorial = []
        opciones_matriz = []

        # 1. VUELO DIRECTO
        if M[u][v] == 1:
            opciones_vectorial.append(("VUELO DIRECTO", [origen, destino]))
            opciones_matriz.append(("VUELO DIRECTO", [origen, destino]))

        # 2. UNA ESCALA
        if M2[u][v] >= 1:
            candidatos_vectorial = []
            candidatos_matriz = []
            for i in range(len(M)):
                if M[u][i] == 1 and M[i][v] == 1 and i != u and i != v:
                    ciudad_escala = ciudades_lista[i]
                    costo = distancia(origen, ciudad_escala) + distancia(ciudad_escala, destino)
                    
                    candidatos_matriz.append((costo, ciudad_escala))
                    
                    if es_avance_valido(origen, ciudad_escala, destino):
                        candidatos_vectorial.append((costo, ciudad_escala))
            
            if candidatos_matriz:
                candidatos_matriz.sort()
                opciones_matriz.append(("1 ESCALA", [origen, candidatos_matriz[0][1], destino]))
            if candidatos_vectorial:
                candidatos_vectorial.sort()
                opciones_vectorial.append(("1 ESCALA", [origen, candidatos_vectorial[0][1], destino]))

        # 3. DOS ESCALAS
        if M3[u][v] >= 1:
            candidatos_vectorial = []
            candidatos_matriz = []
            for i in range(len(M)):
                for j in range(len(M)):
                    if M[u][i] == 1 and M[i][j] == 1 and M[j][v] == 1 and i != u and i != v and j != u and j != v and i != j:
                        esc1 = ciudades_lista[i]
                        esc2 = ciudades_lista[j]
                        costo = distancia(origen, esc1) + distancia(esc1, esc2) + distancia(esc2, destino)
                        
                        candidatos_matriz.append((costo, esc1, esc2))
                        
                        if es_avance_valido(origen, esc1, esc2) and es_avance_valido(esc1, esc2, destino):
                            candidatos_vectorial.append((costo, esc1, esc2))
            
            if candidatos_matriz:
                candidatos_matriz.sort()
                opciones_matriz.append(("2 ESCALAS", [origen, candidatos_matriz[0][1], candidatos_matriz[0][2], destino]))
            if candidatos_vectorial:
                candidatos_vectorial.sort()
                opciones_vectorial.append(("2 ESCALAS", [origen, candidatos_vectorial[0][1], candidatos_vectorial[0][2], destino]))

        # Lógica de Control de Fallback Integrada
        if len(opciones_vectorial) > 0:
            st.session_state.opciones = opciones_vectorial
            st.session_state.usando_respaldo = False
        elif len(opciones_matriz) > 0:
            st.session_state.opciones = opciones_matriz
            st.session_state.usando_respaldo = True
        else:
            st.session_state.opciones = []
            st.session_state.usando_respaldo = False

        st.session_state.origen = origen
        st.session_state.destino = destino

# 6. Renderizado del Gráfico de Rutas Activas
if st.session_state.opciones is not None:
    color_final = colores_dict[color_nombre]
    opciones = st.session_state.opciones

    if len(opciones) > 0:
        st.subheader("Rutas comerciales recomendadas")
        labels = [f"{info}: {' → '.join(ruta)}" for info, ruta in opciones]
        seleccion = st.radio("Elige una ruta para visualizar en el mapa dinámico:", labels)

        idx = labels.index(seleccion)
        info, ruta = opciones[idx]

        G_ruta = nx.DiGraph()
        G_ruta.add_nodes_from(ciudades_lista)
        for k in range(len(ruta) - 1):
            G_ruta.add_edge(ruta[k], ruta[k+1])

        fig, ax = plt.subplots(figsize=(8, 6))
        
        nx.draw_networkx_nodes(G_ruta, posiciones, node_color="#E0E0E0", node_size=400, ax=ax)
        nx.draw_networkx_nodes(G_ruta, posiciones, nodelist=ruta, node_color="#FF4B4B", node_size=500, ax=ax)
        nx.draw_networkx_labels(G_ruta, posiciones, font_size=9, font_weight="bold", ax=ax)
        
        nx.draw_networkx_edges(
            G_ruta, posiciones, 
            edge_color=color_final, 
            width=2.5, 
            arrowsize=18, 
            connectionstyle='arc3,rad=0.15', 
            ax=ax
        )
        
        ax.set_title(f"Ruta Activa Seleccionada: {st.session_state.origen} → {st.session_state.destino}\n({info})")
        ax.grid(True, linestyle='--', alpha=0.2)
        st.pyplot(fig)
        plt.close(fig)