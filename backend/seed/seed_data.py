"""Seed database with realistic demo data."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.graph import GraphStore
from backend.config import settings
from datetime import datetime, timedelta
import random


def seed_demo_data():
    """Load realistic demo dataset."""
    print("🌱 Seeding Financial Crime GraphRAG Platform with demo data...")
    
    graph = GraphStore(settings.graph_path)
    
    # Clear existing data
    graph.graph.clear()
    
    # 1. Create companies with circular ownership
    print("\n📊 Creating companies with circular ownership...")
    
    companies = [
        {
            "node_id": "company_apex_holdings",
            "name": "Apex Holdings Ltd",
            "jurisdiction": "BVI",
            "company_type": "Holding Company",
            "risk_score": 0.65
        },
        {
            "node_id": "company_meridian_capital",
            "name": "Meridian Capital Corp",
            "jurisdiction": "CYM",
            "company_type": "Investment Firm",
            "risk_score": 0.72
        },
        {
            "node_id": "company_zenith_ventures",
            "name": "Zenith Ventures SA",
            "jurisdiction": "PAN",
            "company_type": "Venture Capital",
            "risk_score": 0.68
        }
    ]
    
    for company in companies:
        graph.add_node(
            node_id=company["node_id"],
            node_type="COMPANY",
            attributes=company
        )
    
    # Create circular ownership: Apex -> Meridian -> Zenith -> Apex
    graph.add_edge(
        "company_apex_holdings",
        "company_meridian_capital",
        "OWNS",
        {"ownership_percentage": 45.0, "ownership_type": "direct"}
    )
    graph.add_edge(
        "company_meridian_capital",
        "company_zenith_ventures",
        "OWNS",
        {"ownership_percentage": 60.0, "ownership_type": "direct"}
    )
    graph.add_edge(
        "company_zenith_ventures",
        "company_apex_holdings",
        "OWNS",
        {"ownership_percentage": 35.0, "ownership_type": "indirect"}
    )
    
    print("✅ Created 3 companies with circular ownership pattern")
    
    # 2. Create PEP with family members
    print("\n👤 Creating PEP with family network...")
    
    pep = {
        "node_id": "person_viktor_petrov",
        "name": "Viktor Petrov",
        "nationality": "RUS",
        "pep_status": True,
        "risk_tier": "HIGH"
    }
    
    graph.add_node(pep["node_id"], "PERSON", pep)
    
    # Family members
    family_members = [
        {
            "node_id": "person_elena_petrova",
            "name": "Elena Petrova",
            "nationality": "RUS",
            "pep_status": False,
            "risk_tier": "MEDIUM"
        },
        {
            "node_id": "person_dmitri_petrov",
            "name": "Dmitri Petrov",
            "nationality": "RUS",
            "pep_status": False,
            "risk_tier": "MEDIUM"
        }
    ]
    
    for member in family_members:
        graph.add_node(member["node_id"], "PERSON", member)
        graph.add_edge(
            "person_viktor_petrov",
            member["node_id"],
            "FAMILY_MEMBER_OF",
            {"relationship": "family"}
        )
    
    # Family members own shares in companies
    graph.add_edge(
        "person_elena_petrova",
        "company_apex_holdings",
        "BENEFICIAL_OWNER_OF",
        {"ownership_percentage": 25.0, "verification_status": "verified"}
    )
    
    graph.add_edge(
        "person_dmitri_petrov",
        "company_meridian_capital",
        "BENEFICIAL_OWNER_OF",
        {"ownership_percentage": 15.0, "verification_status": "verified"}
    )
    
    print("✅ Created PEP with 2 family members holding company shares")
    
    # 3. Create sanctioned entities
    print("\n🚫 Creating sanctioned entities...")
    
    sanctions = [
        {
            "node_id": "sanction_ofac_001",
            "list_name": "OFAC_SDN",
            "issuing_authority": "US_TREASURY_OFAC",
            "entry_id": "12345",
            "listed_entity": "Volkov Industries",
            "listing_reason": "Sanctions evasion",
            "listing_date": "2023-03-15"
        },
        {
            "node_id": "sanction_eu_002",
            "list_name": "EU_CONSOLIDATED",
            "issuing_authority": "EUROPEAN_UNION",
            "entry_id": "67890",
            "listed_entity": "Ivanov Trading LLC",
            "listing_reason": "Money laundering",
            "listing_date": "2023-06-20"
        }
    ]
    
    for sanction in sanctions:
        graph.add_node(sanction["node_id"], "SANCTION_LIST", sanction)
    
    # Create sanctioned companies
    sanctioned_companies = [
        {
            "node_id": "company_volkov_industries",
            "name": "Volkov Industries",
            "jurisdiction": "RUS",
            "sanction_status": True,
            "risk_score": 1.0
        },
        {
            "node_id": "company_ivanov_trading",
            "name": "Ivanov Trading LLC",
            "jurisdiction": "BLR",
            "sanction_status": True,
            "risk_score": 1.0
        }
    ]
    
    for company in sanctioned_companies:
        graph.add_node(company["node_id"], "COMPANY", company)
    
    # Link to sanctions lists
    graph.add_edge(
        "company_volkov_industries",
        "sanction_ofac_001",
        "LISTED_ON",
        {"listing_date": "2023-03-15", "reason": "Sanctions evasion"}
    )
    
    graph.add_edge(
        "company_ivanov_trading",
        "sanction_eu_002",
        "LISTED_ON",
        {"listing_date": "2023-06-20", "reason": "Money laundering"}
    )
    
    print("✅ Created 2 sanctioned entities")
    
    # 4. Create nominee director with shell companies
    print("\n🎭 Creating nominee director with shell companies...")
    
    nominee = {
        "node_id": "person_john_smith",
        "name": "John Smith",
        "nationality": "GBR",
        "pep_status": False,
        "risk_tier": "HIGH"
    }
    
    graph.add_node(nominee["node_id"], "PERSON", nominee)
    
    # Create 7 shell companies across 4 jurisdictions
    jurisdictions = ["BVI", "CYM", "PAN", "MLT"]
    shell_companies = []
    
    for i in range(7):
        company = {
            "node_id": f"company_shell_{i+1}",
            "name": f"Global Services {i+1} Ltd",
            "jurisdiction": jurisdictions[i % 4],
            "company_type": "Shell Company",
            "risk_score": 0.85
        }
        shell_companies.append(company)
        graph.add_node(company["node_id"], "COMPANY", company)
        
        # Nominee is director of all
        graph.add_edge(
            "person_john_smith",
            company["node_id"],
            "DIRECTS",
            {"role": "Director", "is_active": True}
        )
    
    print(f"✅ Created nominee director controlling 7 shell companies across 4 jurisdictions")
    
    # 5. Create transaction chain demonstrating layering
    print("\n💸 Creating transaction chain (layering typology)...")
    
    accounts = []
    for i in range(5):
        account = {
            "node_id": f"account_{i+1}",
            "account_id": f"ACC{1000+i}",
            "account_type": "Corporate",
            "currency": "USD",
            "risk_tier": "MEDIUM"
        }
        accounts.append(account)
        graph.add_node(account["node_id"], "ACCOUNT", account)
    
    # Create transaction chain: Account1 -> Account2 -> Account3 -> Account4 -> Account5
    for i in range(4):
        graph.add_edge(
            f"account_{i+1}",
            f"account_{i+2}",
            "TRANSACTS_WITH",
            {
                "frequency": random.randint(5, 20),
                "total_volume": random.uniform(50000, 500000),
                "currency": "USD",
                "risk_score": 0.6
            }
        )
    
    # Link accounts to companies
    graph.add_edge("company_apex_holdings", "account_1", "CONTROLS", {})
    graph.add_edge("company_shell_1", "account_5", "CONTROLS", {})
    
    print("✅ Created transaction chain with 5 accounts demonstrating layering")
    
    # 6. Create connection between regular company and sanctioned entity
    print("\n🔗 Creating hidden connection to sanctioned entity...")
    
    # One of the shell companies is secretly associated with sanctioned entity
    graph.add_edge(
        "company_shell_3",
        "company_volkov_industries",
        "ASSOCIATED_WITH",
        {"relationship_type": "front_company", "confidence": 0.75}
    )
    
    # Shell company transacts with Apex Holdings
    graph.add_edge(
        "company_shell_3",
        "company_apex_holdings",
        "TRANSACTS_WITH",
        {"frequency": 12, "total_volume": 2500000, "currency": "USD", "risk_score": 0.8}
    )
    
    print("✅ Created hidden connection: Apex Holdings -> Shell Company -> Sanctioned Entity")
    
    # Save graph
    graph.save()
    
    # Print summary
    stats = graph.get_stats()
    print("\n" + "="*60)
    print("📈 DEMO DATA SUMMARY")
    print("="*60)
    print(f"Total Nodes: {stats['total_nodes']}")
    print(f"Total Edges: {stats['total_edges']}")
    print("\nNode Types:")
    for node_type, count in stats['node_types'].items():
        print(f"  - {node_type}: {count}")
    print("\nEdge Types:")
    for edge_type, count in stats['edge_types'].items():
        print(f"  - {edge_type}: {count}")
    
    print("\n" + "="*60)
    print("✅ DEMO DATA LOADED SUCCESSFULLY!")
    print("="*60)
    
    print("\n🔍 Try these investigation queries:")
    print("1. 'Are any directors of Apex Holdings connected to sanctioned entities?'")
    print("2. 'Trace the ownership chain of Apex Holdings'")
    print("3. 'Find all companies controlled by John Smith'")
    print("4. 'What are the PEP connections to Apex Holdings?'")
    print("5. 'Show the transaction flow from Apex Holdings'")
    
    print("\n🚀 Start the server with: python -m backend.main")
    print("📊 View graph stats at: http://localhost:8000/graph/stats")
    print("🔎 Run investigation at: http://localhost:8000/investigate")


if __name__ == "__main__":
    seed_demo_data()
