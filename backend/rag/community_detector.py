"""Community detection for hierarchical graph clustering."""
import networkx as nx
from typing import Dict, List, Set, Any
import logging

logger = logging.getLogger(__name__)


class CommunityDetector:
    """Detect communities in the knowledge graph using Louvain algorithm."""
    
    def __init__(self, graph: nx.Graph):
        """Initialize with a NetworkX graph."""
        self.graph = graph
        self.communities = {}
        self.hierarchy = {}
    
    def detect_communities(self, max_levels: int = 3) -> Dict[int, List[Set[str]]]:
        """
        Detect hierarchical communities using Louvain algorithm.
        
        Returns:
            Dict mapping level -> list of communities (sets of node IDs)
        """
        logger.info("Starting community detection...")
        
        # Level 0: Individual nodes
        self.hierarchy[0] = [{node} for node in self.graph.nodes()]
        
        # Level 1+: Hierarchical clustering
        current_graph = self.graph.copy()
        
        for level in range(1, max_levels + 1):
            communities = self._detect_level(current_graph)
            
            if not communities or len(communities) == 1:
                logger.info(f"Stopping at level {level-1}: no more meaningful communities")
                break
            
            self.hierarchy[level] = communities
            logger.info(f"Level {level}: Found {len(communities)} communities")
            
            # Create coarser graph for next level
            current_graph = self._create_coarse_graph(current_graph, communities)
        
        return self.hierarchy
    
    def _detect_level(self, graph: nx.Graph) -> List[Set[str]]:
        """Detect communities at current level using Louvain."""
        try:
            # Use Louvain community detection
            import community as community_louvain
            partition = community_louvain.best_partition(graph)
            
            # Group nodes by community
            communities_dict = {}
            for node, comm_id in partition.items():
                if comm_id not in communities_dict:
                    communities_dict[comm_id] = set()
                communities_dict[comm_id].add(node)
            
            return list(communities_dict.values())
            
        except ImportError:
            # Fallback: Use NetworkX's greedy modularity
            logger.warning("python-louvain not installed, using greedy modularity")
            communities = nx.community.greedy_modularity_communities(graph)
            return [set(comm) for comm in communities]
    
    def _create_coarse_graph(
        self, 
        graph: nx.Graph, 
        communities: List[Set[str]]
    ) -> nx.Graph:
        """Create coarser graph where each community becomes a super-node."""
        coarse = nx.Graph()
        
        # Create mapping from node to community ID
        node_to_comm = {}
        for comm_id, nodes in enumerate(communities):
            for node in nodes:
                node_to_comm[node] = f"comm_{comm_id}"
        
        # Add super-nodes
        for comm_id in range(len(communities)):
            coarse.add_node(f"comm_{comm_id}")
        
        # Add edges between super-nodes
        for u, v in graph.edges():
            comm_u = node_to_comm.get(u)
            comm_v = node_to_comm.get(v)
            
            if comm_u and comm_v and comm_u != comm_v:
                if coarse.has_edge(comm_u, comm_v):
                    coarse[comm_u][comm_v]['weight'] += 1
                else:
                    coarse.add_edge(comm_u, comm_v, weight=1)
        
        return coarse
    
    def get_community_members(self, level: int, community_idx: int) -> Set[str]:
        """Get all node IDs in a specific community."""
        if level not in self.hierarchy:
            return set()
        
        if community_idx >= len(self.hierarchy[level]):
            return set()
        
        return self.hierarchy[level][community_idx]
    
    def get_node_community(self, node_id: str, level: int = 1) -> int:
        """Find which community a node belongs to at given level."""
        if level not in self.hierarchy:
            return -1
        
        for idx, community in enumerate(self.hierarchy[level]):
            if node_id in community:
                return idx
        
        return -1
    
    def get_community_stats(self, level: int) -> List[Dict[str, Any]]:
        """Get statistics for all communities at a level."""
        if level not in self.hierarchy:
            return []
        
        stats = []
        for idx, community in enumerate(self.hierarchy[level]):
            subgraph = self.graph.subgraph(community)
            
            stats.append({
                'community_id': idx,
                'level': level,
                'size': len(community),
                'nodes': list(community),
                'edges': subgraph.number_of_edges(),
                'density': nx.density(subgraph) if len(community) > 1 else 0
            })
        
        return stats
