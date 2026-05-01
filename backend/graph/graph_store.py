"""Graph store using NetworkX with GraphML persistence."""
import networkx as nx
from typing import List, Dict, Any, Optional, Set
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class GraphStore:
    """Core graph database using NetworkX with persistence."""
    
    def __init__(self, graph_path: str = "data/financial_graph.graphml"):
        """Initialize NetworkX graph with GraphML persistence."""
        self.graph_path = Path(graph_path)
        self.graph: nx.MultiDiGraph = nx.MultiDiGraph()
        
        # Create data directory if it doesn't exist
        self.graph_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Load existing graph if available
        if self.graph_path.exists():
            self.load()
            logger.info(f"Loaded graph with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges")
        else:
            logger.info("Initialized new empty graph")
    
    def add_node(self, node_id: str, node_type: str, attributes: Dict[str, Any]) -> None:
        """Add node to graph with type and attributes."""
        attributes["node_type"] = node_type
        attributes["node_id"] = node_id
        
        # Add timestamps if not present
        if "created_at" not in attributes:
            attributes["created_at"] = datetime.now().isoformat()
        attributes["updated_at"] = datetime.now().isoformat()
        
        self.graph.add_node(node_id, **attributes)
        logger.debug(f"Added node {node_id} of type {node_type}")
    
    def add_edge(self, source: str, target: str, edge_type: str, attributes: Dict[str, Any]) -> None:
        """Add directed edge with type and attributes."""
        # Verify nodes exist
        if source not in self.graph:
            raise ValueError(f"Source node {source} does not exist")
        if target not in self.graph:
            raise ValueError(f"Target node {target} does not exist")
        
        attributes["edge_type"] = edge_type
        attributes["created_at"] = datetime.now().isoformat()
        
        self.graph.add_edge(source, target, **attributes)
        logger.debug(f"Added edge {source} -> {target} of type {edge_type}")
    
    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve node with all attributes."""
        if node_id not in self.graph:
            return None
        return dict(self.graph.nodes[node_id])
    
    def get_neighbors(
        self, 
        node_id: str, 
        edge_type: Optional[str] = None, 
        direction: str = "out"
    ) -> List[str]:
        """
        Get neighboring nodes, optionally filtered by edge type and direction.
        
        Args:
            node_id: Node to get neighbors for
            edge_type: Filter by edge type (optional)
            direction: "out" for outgoing, "in" for incoming, "both" for both
            
        Returns:
            List of neighbor node IDs
        """
        if node_id not in self.graph:
            return []
        
        neighbors = []
        
        if direction in ["out", "both"]:
            for _, target, data in self.graph.out_edges(node_id, data=True):
                if edge_type is None or data.get("edge_type") == edge_type:
                    neighbors.append(target)
        
        if direction in ["in", "both"]:
            for source, _, data in self.graph.in_edges(node_id, data=True):
                if edge_type is None or data.get("edge_type") == edge_type:
                    neighbors.append(source)
        
        return list(set(neighbors))  # Remove duplicates
    
    def bfs_traversal(
        self, 
        start_node: str, 
        max_depth: int, 
        edge_types: Optional[List[str]] = None
    ) -> Dict[str, int]:
        """
        BFS traversal returning {node_id: depth}.
        
        Args:
            start_node: Starting node
            max_depth: Maximum depth to traverse
            edge_types: Filter by edge types (optional)
            
        Returns:
            Dictionary mapping node_id to depth
        """
        if start_node not in self.graph:
            return {}
        
        visited = {start_node: 0}
        queue = [(start_node, 0)]
        
        while queue:
            current, depth = queue.pop(0)
            
            if depth >= max_depth:
                continue
            
            # Get neighbors
            for neighbor in self.get_neighbors(current, direction="both"):
                if neighbor in visited:
                    continue
                
                # Check edge type filter
                if edge_types:
                    # Check if any edge between current and neighbor matches filter
                    edges_match = False
                    for _, _, data in self.graph.edges(current, data=True):
                        if data.get("edge_type") in edge_types:
                            edges_match = True
                            break
                    if not edges_match:
                        continue
                
                visited[neighbor] = depth + 1
                queue.append((neighbor, depth + 1))
        
        return visited
    
    def shortest_path(
        self, 
        source: str, 
        target: str, 
        edge_types: Optional[List[str]] = None
    ) -> List[str]:
        """Find shortest path between nodes."""
        if source not in self.graph or target not in self.graph:
            return []
        
        try:
            # If edge types specified, create filtered view
            if edge_types:
                # Create subgraph with only specified edge types
                edges_to_keep = [
                    (u, v, k) for u, v, k, d in self.graph.edges(keys=True, data=True)
                    if d.get("edge_type") in edge_types
                ]
                subgraph = self.graph.edge_subgraph(edges_to_keep)
                return nx.shortest_path(subgraph, source, target)
            else:
                return nx.shortest_path(self.graph, source, target)
        except nx.NetworkXNoPath:
            return []
    
    def detect_cycles(self, node_id: str, edge_type: str = "OWNS") -> List[List[str]]:
        """Detect circular ownership or other cycles."""
        if node_id not in self.graph:
            return []
        
        # Create subgraph with only specified edge type
        edges_to_keep = [
            (u, v, k) for u, v, k, d in self.graph.edges(keys=True, data=True)
            if d.get("edge_type") == edge_type
        ]
        subgraph = self.graph.edge_subgraph(edges_to_keep)
        
        # Find all simple cycles containing the node
        cycles = []
        try:
            all_cycles = nx.simple_cycles(subgraph.to_directed())
            for cycle in all_cycles:
                if node_id in cycle:
                    cycles.append(cycle)
        except Exception as e:
            logger.error(f"Error detecting cycles: {e}")
        
        return cycles
    
    def subgraph(self, node_ids: Set[str]) -> nx.MultiDiGraph:
        """Extract subgraph containing specified nodes."""
        return self.graph.subgraph(node_ids).copy()
    
    def save(self) -> None:
        """Persist graph to GraphML file."""
        try:
            # Convert datetime objects to strings for GraphML compatibility
            graph_copy = self.graph.copy()
            for node, data in graph_copy.nodes(data=True):
                for key, value in data.items():
                    if isinstance(value, (datetime, list, dict)):
                        data[key] = str(value)
            
            for u, v, k, data in graph_copy.edges(keys=True, data=True):
                for key, value in data.items():
                    if isinstance(value, (datetime, list, dict)):
                        data[key] = str(value)
            
            nx.write_graphml(graph_copy, str(self.graph_path))
            logger.info(f"Saved graph to {self.graph_path}")
        except Exception as e:
            logger.error(f"Failed to save graph: {e}")
    
    def load(self) -> None:
        """Load graph from GraphML file."""
        try:
            self.graph = nx.read_graphml(str(self.graph_path))
            # Convert to MultiDiGraph if needed
            if not isinstance(self.graph, nx.MultiDiGraph):
                self.graph = nx.MultiDiGraph(self.graph)
            logger.info(f"Loaded graph from {self.graph_path}")
        except Exception as e:
            logger.error(f"Failed to load graph: {e}")
            self.graph = nx.MultiDiGraph()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get graph statistics."""
        node_types = {}
        for node, data in self.graph.nodes(data=True):
            node_type = data.get("node_type", "UNKNOWN")
            node_types[node_type] = node_types.get(node_type, 0) + 1
        
        edge_types = {}
        for u, v, data in self.graph.edges(data=True):
            edge_type = data.get("edge_type", "UNKNOWN")
            edge_types[edge_type] = edge_types.get(edge_type, 0) + 1
        
        return {
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "node_types": node_types,
            "edge_types": edge_types
        }
