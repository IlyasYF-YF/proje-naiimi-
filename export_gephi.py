import networkx as nx

print("📂 Chargement du graphe...")
G = nx.read_edgelist(
    'com-dblp.ungraph.txt.gz',
    comments='#',
    nodetype=int
)

print("🔄 Application LPA...")
communities_generator = nx.community.label_propagation_communities(G)
communities = sorted(communities_generator, key=len, reverse=True)

# Assigner communauté à chaque nœud
node_community = {}
for comm_id, comm in enumerate(communities):
    for node in comm:
        node_community[node] = comm_id

# Prendre top 5 communautés
top5_nodes = []
for comm in communities[:5]:
    top5_nodes.extend(list(comm)[:200])

subgraph = G.subgraph(top5_nodes).copy()

# Ajouter attribut communauté sur chaque nœud
for node in subgraph.nodes():
    subgraph.nodes[node]['communaute'] = node_community[node]
    subgraph.nodes[node]['label'] = f"Employe_{node}"

# Exporter en GEXF pour Gephi
print("💾 Export vers Gephi...")
nx.write_gexf(subgraph, "graphe_communautes.gexf")
print("✅ Fichier 'graphe_communautes.gexf' créé !")
print("🎉 Ouvre ce fichier dans Gephi !")