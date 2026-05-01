"""Graph intelligence API routes."""
from fastapi import APIRouter, HTTPException
from typing import Optional, List
from pydantic import BaseModel
from backend.graph import GraphStore
from backend.config import settings

router = APIRouter(prefix="/graph", tags=["graph"])

# Initialize graph store
graph_store = GraphStore(settings.graph_path)


class NodeCreate(BaseModel):
    """Request model for creating a node."""
    node_id: str
    node_type: str
    attributes: dict


class EdgeCreate(BaseModel):
    """Request model for creating an edge."""
    source: str
    target: str
    edge_type: str
    attributes: dict


@router.get("/stats")
async def get_graph_stats():
    """Get graph statistics."""
    return graph_store.get_stats()


@router.get("/entity/{entity_id}")
async def get_entity(entity_id: str):
    """Get full entity profile."""
    node = graph_store.get_node(entity_id)
    
    if not node:
        raise HTTPException(status_code=404, detail=f"Entity {entity_id} not found")
    
    # Get all relationships
    outgoing = graph_store.get_neighbors(entity_id, direction="out")
    incoming = graph_store.get_neighbors(entity_id, direction="in")
    
    return {
        "entity": node,
        "relationships": {
            "outgoing": outgoing,
            "incoming": incoming,
            "total": len(outgoing) + len(incoming)
        }
    }


@router.get("/ownership-chain/{entity_id}")
async def get_ownership_chain(entity_id: str, max_depth: int = 4):
    """Get full ownership tree."""
    node = graph_store.get_node(entity_id)
    
    if not node:
        raise HTTPException(status_code=404, detail=f"Entity {entity_id} not found")
    
    # BFS traversal on OWNS and BENEFICIAL_OWNER_OF edges
    visited = graph_store.bfs_traversal(
        entity_id, 
        max_depth=max_depth,
        edge_types=["OWNS", "BENEFICIAL_OWNER_OF"]
    )
    
    # Build ownership tree structure
    tree = {
        "root": entity_id,
        "root_entity": node,
        "depth": max_depth,
        "entities": {}
    }
    
    for node_id, depth in visited.items():
        entity = graph_store.get_node(node_id)
        tree["entities"][node_id] = {
            "entity": entity,
            "depth": depth
        }
    
    return tree


@router.get("/shortest-path")
async def get_shortest_path(
    from_id: str,
    to_id: str,
    edge_types: Optional[str] = None
):
    """Find shortest path between two entities."""
    edge_type_list = edge_types.split(",") if edge_types else None
    
    path = graph_store.shortest_path(from_id, to_id, edge_type_list)
    
    if not path:
        return {
            "found": False,
            "message": f"No path found between {from_id} and {to_id}"
        }
    
    # Get entity details for each node in path
    path_entities = []
    for node_id in path:
        entity = graph_store.get_node(node_id)
        path_entities.append({
            "node_id": node_id,
            "entity": entity
        })
    
    return {
        "found": True,
        "path_length": len(path) - 1,
        "path": path,
        "entities": path_entities
    }


@router.get("/subgraph/{entity_id}")
async def get_subgraph(
    entity_id: str,
    depth: int = 3,
    edge_types: Optional[str] = None
):
    """Get filtered subgraph for visualization."""
    edge_type_list = edge_types.split(",") if edge_types else None
    
    # BFS traversal
    visited = graph_store.bfs_traversal(entity_id, depth, edge_type_list)
    
    # Extract subgraph
    subgraph = graph_store.subgraph(set(visited.keys()))
    
    # Convert to JSON format for frontend
    nodes = []
    edges = []
    
    for node_id in subgraph.nodes():
        node_data = graph_store.get_node(node_id)
        nodes.append({
            "id": node_id,
            "type": node_data.get("node_type", "UNKNOWN"),
            "label": node_data.get("name", node_id),
            "data": node_data
        })
    
    for source, target, data in subgraph.edges(data=True):
        edges.append({
            "source": source,
            "target": target,
            "type": data.get("edge_type", "UNKNOWN"),
            "data": data
        })
    
    return {
        "nodes": nodes,
        "edges": edges,
        "node_count": len(nodes),
        "edge_count": len(edges)
    }


@router.post("/node")
async def create_node(node: NodeCreate):
    """Create a new node in the graph."""
    try:
        graph_store.add_node(node.node_id, node.node_type, node.attributes)
        graph_store.save()
        return {"status": "success", "node_id": node.node_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/edge")
async def create_edge(edge: EdgeCreate):
    """Create a new edge in the graph."""
    try:
        graph_store.add_edge(edge.source, edge.target, edge.edge_type, edge.attributes)
        graph_store.save()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
