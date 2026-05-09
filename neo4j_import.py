import networkx as nx
from neo4j import GraphDatabase
import time

# ============================================
# CONFIGURATION NEO4J
# ============================================
URI = "neo4j://127.0.0.1:7687"
USERNAME = "neo4j"
PASSWORD = "IlyasYF2004"

# ============================================
# 1. CHARGER LE GRAPHE NETWORKX
# ============================================
print("📂 Chargement du graphe DBLP...")
G = nx.read_edgelist(
    'com-dblp.ungraph.txt.gz',
    comments='#',
    nodetype=int
)
print(f"✅ Graphe chargé : {G.number_of_nodes()} nœuds")

# ============================================
# 2. APPLIQUER LPA ET RÉCUPÉRER LES COMMUNAUTÉS
# ============================================
print("\n🔄 Application LPA...")
communities_generator = nx.community.label_propagation_communities(G)
communities = sorted(communities_generator, key=len, reverse=True)
print(f"✅ {len(communities)} communautés détectées")

# Créer un dict : nœud -> id communauté
node_community = {}
for comm_id, comm in enumerate(communities):
    for node in comm:
        node_community[node] = comm_id

# ============================================
# 3. PRENDRE UN SOUS-GRAPHE (TOP 5 COMMUNAUTÉS)
# ============================================
print("\n📊 Préparation du sous-graphe (Top 5 communautés)...")

top5_nodes = []
for comm in communities[:5]:
    top5_nodes.extend(list(comm)[:200])  # max 200 noeuds par communauté

subgraph = G.subgraph(top5_nodes)
print(f"✅ Sous-graphe : {subgraph.number_of_nodes()} nœuds, {subgraph.number_of_edges()} arêtes")

# ============================================
# 4. IMPORTER DANS NEO4J
# ============================================
print("\n🚀 Import dans Neo4j...")

driver = GraphDatabase.driver(URI, auth=(USERNAME, PASSWORD))

def import_data(tx, nodes, edges, node_community):
    # Créer les nœuds
    for node_id in nodes:
        comm_id = node_community.get(node_id, -1)
        tx.run("""
            MERGE (e:Employe {id: $id})
            SET e.communaute = $communaute,
                e.nom = $nom
        """, id=node_id,
             communaute=comm_id,
             nom=f"Employe_{node_id}")

    # Créer les relations
    for u, v in edges:
        tx.run("""
            MATCH (a:Employe {id: $id1})
            MATCH (b:Employe {id: $id2})
            MERGE (a)-[:COLLABORE_AVEC]->(b)
        """, id1=u, id2=v)

# Importer par batch de 500
nodes_list = list(subgraph.nodes())
edges_list = list(subgraph.edges())

print(f"   Import de {len(nodes_list)} nœuds...")
BATCH = 500

with driver.session() as session:
    # Nœuds par batch
    for i in range(0, len(nodes_list), BATCH):
        batch = nodes_list[i:i+BATCH]
        with session.begin_transaction() as tx:
            for node_id in batch:
                comm_id = node_community.get(node_id, -1)
                tx.run("""
                    MERGE (e:Employe {id: $id})
                    SET e.communaute = $communaute,
                        e.nom = $nom
                """, id=node_id,
                     communaute=comm_id,
                     nom=f"Employe_{node_id}")
            tx.commit()
        print(f"   ✅ Nœuds {i} → {min(i+BATCH, len(nodes_list))}")

    print(f"\n   Import de {len(edges_list)} arêtes...")
    # Arêtes par batch
    for i in range(0, len(edges_list), BATCH):
        batch = edges_list[i:i+BATCH]
        with session.begin_transaction() as tx:
            for u, v in batch:
                tx.run("""
                    MATCH (a:Employe {id: $id1})
                    MATCH (b:Employe {id: $id2})
                    MERGE (a)-[:COLLABORE_AVEC]->(b)
                """, id1=u, id2=v)
            tx.commit()
        print(f"   ✅ Arêtes {i} → {min(i+BATCH, len(edges_list))}")

# ============================================
# 5. VÉRIFICATION
# ============================================
print("\n🔍 Vérification dans Neo4j...")
with driver.session() as session:
    result = session.run("MATCH (e:Employe) RETURN count(e) as total")
    total = result.single()["total"]
    print(f"   ✅ Nœuds dans Neo4j : {total}")

    result = session.run("MATCH ()-[r:COLLABORE_AVEC]->() RETURN count(r) as total")
    total_rel = result.single()["total"]
    print(f"   ✅ Relations dans Neo4j : {total_rel}")

    result = session.run("""
        MATCH (e:Employe)
        RETURN e.communaute as comm, count(e) as membres
        ORDER BY membres DESC LIMIT 5
    """)
    print(f"\n   📊 Top 5 communautés dans Neo4j :")
    for record in result:
        print(f"      Communauté {record['comm']} : {record['membres']} membres")

driver.close()
print("\n🎉 IMPORT TERMINÉ AVEC SUCCÈS !")