import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd

# ============================================
# 1. CHARGER LE DATASET DBLP
# ============================================
print("Chargement du graphe...")

G = nx.read_edgelist(
    'com-dblp.ungraph.txt.gz',  # mets le chemin correct
    comments='#',
    nodetype=int
)

print("✅ Graphe chargé !")

# ============================================
# 2. EXPLORER LE GRAPHE
# ============================================
print(f"\n📊 STATISTIQUES DU GRAPHE :")
print(f"   Nombre de nœuds (employés) : {G.number_of_nodes()}")
print(f"   Nombre d'arêtes (collaborations) : {G.number_of_edges()}")
print(f"   Le graphe est connexe : {nx.is_connected(G)}")

# Degré moyen (combien de collaborateurs en moyenne)
degrees = [d for n, d in G.degree()]
print(f"   Degré moyen : {sum(degrees)/len(degrees):.2f}")
print(f"   Degré max : {max(degrees)}")
print(f"   Degré min : {min(degrees)}")

# ============================================
# 3. VISUALISER UN SOUS-GRAPHE (100 noeuds)
# ============================================
print("\n📈 Visualisation d'un sous-graphe...")

# Prendre les 100 premiers noeuds pour visualiser
nodes_sample = list(G.nodes())[:100]
subgraph = G.subgraph(nodes_sample)

plt.figure(figsize=(12, 8))
pos = nx.spring_layout(subgraph, seed=42)
nx.draw(subgraph,
        pos,
        node_size=50,
        node_color='steelblue',
        edge_color='gray',
        alpha=0.7,
        with_labels=False)
plt.title("Sous-graphe DBLP - 100 nœuds (réseau de collaborations)", fontsize=14)
plt.tight_layout()
plt.savefig('graphe_visualisation.png', dpi=150)
plt.show()
print("✅ Visualisation sauvegardée !")

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np
from collections import Counter

# ============================================
# 4. APPLIQUER L'ALGORITHME LPA
# ============================================
print("\n🔄 Application de l'algorithme LPA...")
print("   (Cela peut prendre 1-2 minutes sur 317k noeuds...)")

# Appliquer LPA directement avec NetworkX
communities_generator = nx.community.label_propagation_communities(G)
communities = list(communities_generator)

print(f"✅ LPA terminé !")
print(f"\n🏘️ RÉSULTATS DES COMMUNAUTÉS :")
print(f"   Nombre de communautés détectées : {len(communities)}")

# Trier par taille
communities_sorted = sorted(communities, key=len, reverse=True)

# Afficher les 10 plus grandes communautés
print(f"\n📊 Top 10 des plus grandes communautés :")
for i, comm in enumerate(communities_sorted[:10]):
    print(f"   Communauté {i+1} : {len(comm)} membres")

# Statistiques générales
sizes = [len(c) for c in communities]
print(f"\n📈 STATISTIQUES :")
print(f"   Taille moyenne des communautés : {np.mean(sizes):.2f}")
print(f"   Taille max : {max(sizes)}")
print(f"   Taille min : {min(sizes)}")
print(f"   Communautés avec 1 seul membre : {sum(1 for s in sizes if s == 1)}")

# ============================================
# 5. VISUALISER LES COMMUNAUTÉS (sous-graphe)
# ============================================
print("\n📈 Visualisation des communautés...")

# Prendre les 5 plus grandes communautés, max 50 noeuds chacune
nodes_to_show = []
community_labels = {}
colors_list = []
color_map = ['#e74c3c','#3498db','#2ecc71','#f39c12','#9b59b6']

for idx, comm in enumerate(communities_sorted[:5]):
    sample = list(comm)[:50]  # max 50 noeuds par communauté
    nodes_to_show.extend(sample)
    for node in sample:
        community_labels[node] = idx

subgraph = G.subgraph(nodes_to_show)

# Couleur selon communauté
node_colors = [color_map[community_labels[n]] for n in subgraph.nodes()]

plt.figure(figsize=(14, 10))
pos = nx.spring_layout(subgraph, seed=42, k=0.5)
nx.draw(subgraph,
        pos,
        node_color=node_colors,
        node_size=80,
        edge_color='gray',
        alpha=0.8,
        with_labels=False)

# Légende
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=color_map[i], label=f'Communauté {i+1} ({len(communities_sorted[i])} membres)')
                   for i in range(5)]
plt.legend(handles=legend_elements, loc='upper left', fontsize=9)
plt.title("Détection de Communautés par LPA - DBLP Network", fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('communautes_LPA.png', dpi=150)
plt.show()
print("✅ Visualisation des communautés sauvegardée !")

# ============================================
# 6. SAUVEGARDER LES RÉSULTATS
# ============================================
print("\n💾 Sauvegarde des résultats...")

with open('resultats_communautes.txt', 'w') as f:
    f.write(f"=== RÉSULTATS LPA - DBLP Network ===\n\n")
    f.write(f"Nombre total de communautés : {len(communities)}\n")
    f.write(f"Taille moyenne : {np.mean(sizes):.2f}\n")
    f.write(f"Taille max : {max(sizes)}\n\n")
    f.write(f"Top 20 communautés :\n")
    for i, comm in enumerate(communities_sorted[:20]):
        f.write(f"  Communauté {i+1} : {len(comm)} membres\n")

print("✅ Résultats sauvegardés dans 'resultats_communautes.txt'")
print("\n🎉 ÉTAPE 3 TERMINÉE !")