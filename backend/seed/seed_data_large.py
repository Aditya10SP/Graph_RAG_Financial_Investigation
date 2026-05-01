"""Seed database with large realistic demo data - 50+ entities."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.graph import GraphStore
from backend.config import settings
from datetime import datetime, timedelta
import random


def seed_demo_data():
    """Load large realistic dataset with 50+ entities."""
    print("🌱 Seeding Financial Crime GraphRAG Platform with LARGE demo data...")
    
    graph = GraphStore(settings.graph_path)
    
    # Clear existing data
    graph.graph.clear()
    
    print("\n📊 Creating comprehensive financial crime network...")
    
    # 1. Create 20 companies across different jurisdictions
    print("\n🏢 Creating 20 companies...")
    
    companies = [
        {"id": "company_apex_holdings", "name": "Apex Holdings Ltd", "jurisdiction": "BVI", "type": "Holding Company", "risk": 0.65},
        {"id": "company_meridian_capital", "name": "Meridian Capital Corp", "jurisdiction": "CYM", "type": "Investment Firm", "risk": 0.72},
        {"id": "company_zenith_ventures", "name": "Zenith Ventures SA", "jurisdiction": "PAN", "type": "Venture Capital", "risk": 0.68},
        {"id": "company_global_trade", "name": "Global Trade Partners", "jurisdiction": "SGP", "type": "Trading", "risk": 0.45},
        {"id": "company_pacific_imports", "name": "Pacific Imports LLC", "jurisdiction": "USA", "type": "Import/Export", "risk": 0.35},
        {"id": "company_euro_finance", "name": "Euro Finance Group", "jurisdiction": "LUX", "type": "Financial Services", "risk": 0.55},
        {"id": "company_asian_holdings", "name": "Asian Holdings PTE", "jurisdiction": "SGP", "type": "Holding Company", "risk": 0.60},
        {"id": "company_caribbean_trust", "name": "Caribbean Trust Co", "jurisdiction": "BVI", "type": "Trust Company", "risk": 0.75},
        {"id": "company_offshore_services", "name": "Offshore Services Ltd", "jurisdiction": "CYM", "type": "Corporate Services", "risk": 0.80},
        {"id": "company_diamond_trading", "name": "Diamond Trading International", "jurisdiction": "UAE", "type": "Commodities", "risk": 0.50},
        {"id": "company_tech_innovations", "name": "Tech Innovations Inc", "jurisdiction": "USA", "type": "Technology", "risk": 0.25},
        {"id": "company_real_estate_fund", "name": "Global Real Estate Fund", "jurisdiction": "LUX", "type": "Real Estate", "risk": 0.40},
        {"id": "company_shipping_logistics", "name": "Maritime Shipping & Logistics", "jurisdiction": "PAN", "type": "Shipping", "risk": 0.55},
        {"id": "company_energy_resources", "name": "Energy Resources Corp", "jurisdiction": "NOR", "type": "Energy", "risk": 0.30},
        {"id": "company_pharma_distribution", "name": "Pharma Distribution Network", "jurisdiction": "CHE", "type": "Pharmaceuticals", "risk": 0.35},
        {"id": "company_consulting_group", "name": "Strategic Consulting Group", "jurisdiction": "GBR", "type": "Consulting", "risk": 0.20},
        {"id": "company_mining_operations", "name": "Global Mining Operations", "jurisdiction": "AUS", "type": "Mining", "risk": 0.45},
        {"id": "company_telecom_services", "name": "Telecom Services International", "jurisdiction": "IRL", "type": "Telecommunications", "risk": 0.30},
        {"id": "company_automotive_parts", "name": "Automotive Parts Supply", "jurisdiction": "DEU", "type": "Manufacturing", "risk": 0.25},
        {"id": "company_food_distribution", "name": "Food Distribution Network", "jurisdiction": "NLD", "type": "Food & Beverage", "risk": 0.20}
    ]
    
    for company in companies:
        graph.add_node(
            node_id=company["id"],
            node_type="COMPANY",
            attributes={
                "name": company["name"],
                "jurisdiction": company["jurisdiction"],
                "company_type": company["type"],
                "risk_score": company["risk"]
            }
        )
    
    print(f"✅ Created {len(companies)} companies")
    
    # 2. Create 15 persons (directors, beneficial owners, PEPs)
    print("\n👥 Creating 15 persons...")
    
    persons = [
        {"id": "person_viktor_petrov", "name": "Viktor Petrov", "nationality": "RUS", "pep": True, "risk": "HIGH"},
        {"id": "person_elena_petrova", "name": "Elena Petrova", "nationality": "RUS", "pep": False, "risk": "MEDIUM"},
        {"id": "person_dmitri_petrov", "name": "Dmitri Petrov", "nationality": "RUS", "pep": False, "risk": "MEDIUM"},
        {"id": "person_john_smith", "name": "John Smith", "nationality": "GBR", "pep": False, "risk": "HIGH"},
        {"id": "person_maria_garcia", "name": "Maria Garcia", "nationality": "ESP", "pep": False, "risk": "LOW"},
        {"id": "person_chen_wei", "name": "Chen Wei", "nationality": "CHN", "pep": True, "risk": "HIGH"},
        {"id": "person_ahmed_hassan", "name": "Ahmed Hassan", "nationality": "UAE", "pep": False, "risk": "MEDIUM"},
        {"id": "person_sarah_johnson", "name": "Sarah Johnson", "nationality": "USA", "pep": False, "risk": "LOW"},
        {"id": "person_pierre_dubois", "name": "Pierre Dubois", "nationality": "FRA", "pep": False, "risk": "LOW"},
        {"id": "person_hans_mueller", "name": "Hans Mueller", "nationality": "DEU", "pep": False, "risk": "LOW"},
        {"id": "person_yuki_tanaka", "name": "Yuki Tanaka", "nationality": "JPN", "pep": False, "risk": "LOW"},
        {"id": "person_raj_patel", "name": "Raj Patel", "nationality": "IND", "pep": False, "risk": "MEDIUM"},
        {"id": "person_olga_ivanova", "name": "Olga Ivanova", "nationality": "RUS", "pep": False, "risk": "MEDIUM"},
        {"id": "person_carlos_rodriguez", "name": "Carlos Rodriguez", "nationality": "MEX", "pep": False, "risk": "MEDIUM"},
        {"id": "person_anna_kowalski", "name": "Anna Kowalski", "nationality": "POL", "pep": False, "risk": "LOW"}
    ]
    
    for person in persons:
        graph.add_node(
            node_id=person["id"],
            node_type="PERSON",
            attributes={
                "name": person["name"],
                "nationality": person["nationality"],
                "pep_status": person["pep"],
                "risk_tier": person["risk"]
            }
        )
    
    print(f"✅ Created {len(persons)} persons")
    
    # 3. Create 10 shell companies
    print("\n🎭 Creating 10 shell companies...")
    
    shell_companies = []
    jurisdictions = ["BVI", "CYM", "PAN", "MLT", "BLZ", "VGB"]
    
    for i in range(10):
        company_id = f"company_shell_{i+1}"
        shell_companies.append(company_id)
        graph.add_node(
            node_id=company_id,
            node_type="COMPANY",
            attributes={
                "name": f"Global Services {i+1} Ltd",
                "jurisdiction": jurisdictions[i % len(jurisdictions)],
                "company_type": "Shell Company",
                "risk_score": 0.85
            }
        )
    
    print(f"✅ Created {len(shell_companies)} shell companies")
    
    # 4. Create sanctioned entities
    print("\n🚫 Creating sanctioned entities...")
    
    sanctions = [
        {"id": "sanction_ofac_001", "list": "OFAC_SDN", "entity": "Volkov Industries", "reason": "Sanctions evasion"},
        {"id": "sanction_ofac_002", "list": "OFAC_SDN", "entity": "Petrov Enterprises", "reason": "Money laundering"},
        {"id": "sanction_eu_001", "list": "EU_CONSOLIDATED", "entity": "Ivanov Trading LLC", "reason": "Money laundering"},
        {"id": "sanction_eu_002", "list": "EU_CONSOLIDATED", "entity": "Eastern Holdings", "reason": "Sanctions evasion"},
        {"id": "sanction_un_001", "list": "UN_SANCTIONS", "entity": "Global Arms Trading", "reason": "Arms trafficking"}
    ]
    
    for sanction in sanctions:
        graph.add_node(
            node_id=sanction["id"],
            node_type="SANCTION_LIST",
            attributes={
                "list_name": sanction["list"],
                "issuing_authority": sanction["list"].split("_")[0],
                "listed_entity": sanction["entity"],
                "listing_reason": sanction["reason"],
                "listing_date": "2023-06-15"
            }
        )
    
    # Create sanctioned companies
    sanctioned_companies = [
        {"id": "company_volkov_industries", "name": "Volkov Industries", "jurisdiction": "RUS"},
        {"id": "company_ivanov_trading", "name": "Ivanov Trading LLC", "jurisdiction": "BLR"},
        {"id": "company_eastern_holdings", "name": "Eastern Holdings", "jurisdiction": "RUS"},
        {"id": "company_global_arms", "name": "Global Arms Trading", "jurisdiction": "SYR"}
    ]
    
    for company in sanctioned_companies:
        graph.add_node(
            node_id=company["id"],
            node_type="COMPANY",
            attributes={
                "name": company["name"],
                "jurisdiction": company["jurisdiction"],
                "sanction_status": True,
                "risk_score": 1.0
            }
        )
    
    # Link to sanctions lists
    graph.add_edge("company_volkov_industries", "sanction_ofac_001", "LISTED_ON", {"listing_date": "2023-06-15"})
    graph.add_edge("company_ivanov_trading", "sanction_eu_001", "LISTED_ON", {"listing_date": "2023-06-15"})
    graph.add_edge("company_eastern_holdings", "sanction_eu_002", "LISTED_ON", {"listing_date": "2023-06-15"})
    graph.add_edge("company_global_arms", "sanction_un_001", "LISTED_ON", {"listing_date": "2023-06-15"})
    
    print(f"✅ Created {len(sanctioned_companies)} sanctioned entities")
    
    # 5. Create 20 accounts
    print("\n💳 Creating 20 accounts...")
    
    for i in range(20):
        account_id = f"account_{i+1}"
        graph.add_node(
            node_id=account_id,
            node_type="ACCOUNT",
            attributes={
                "account_id": f"ACC{1000+i}",
                "account_type": random.choice(["Corporate", "Personal", "Trust"]),
                "currency": random.choice(["USD", "EUR", "GBP", "CHF"]),
                "risk_tier": random.choice(["LOW", "MEDIUM", "HIGH"])
            }
        )
    
    print("✅ Created 20 accounts")
    
    # 6. Create complex ownership structures
    print("\n🔗 Creating ownership relationships...")
    
    # Circular ownership: Apex -> Meridian -> Zenith -> Apex
    graph.add_edge("company_apex_holdings", "company_meridian_capital", "OWNS", 
                   {"ownership_percentage": 45.0, "ownership_type": "direct"})
    graph.add_edge("company_meridian_capital", "company_zenith_ventures", "OWNS",
                   {"ownership_percentage": 60.0, "ownership_type": "direct"})
    graph.add_edge("company_zenith_ventures", "company_apex_holdings", "OWNS",
                   {"ownership_percentage": 35.0, "ownership_type": "indirect"})
    
    # More ownership chains
    graph.add_edge("company_apex_holdings", "company_global_trade", "OWNS",
                   {"ownership_percentage": 75.0, "ownership_type": "direct"})
    graph.add_edge("company_meridian_capital", "company_pacific_imports", "OWNS",
                   {"ownership_percentage": 55.0, "ownership_type": "direct"})
    graph.add_edge("company_euro_finance", "company_asian_holdings", "OWNS",
                   {"ownership_percentage": 80.0, "ownership_type": "direct"})
    graph.add_edge("company_caribbean_trust", "company_offshore_services", "OWNS",
                   {"ownership_percentage": 100.0, "ownership_type": "direct"})
    
    # Shell companies owned by various entities
    for i, shell in enumerate(shell_companies[:5]):
        graph.add_edge("company_caribbean_trust", shell, "OWNS",
                       {"ownership_percentage": 100.0, "ownership_type": "direct"})
    
    print("✅ Created ownership relationships")
    
    # 7. Create director relationships
    print("\n👔 Creating director relationships...")
    
    # John Smith is nominee director of 7 shell companies
    for shell in shell_companies[:7]:
        graph.add_edge("person_john_smith", shell, "DIRECTS",
                       {"role": "Director", "is_active": True})
    
    # Other directors
    graph.add_edge("person_viktor_petrov", "company_apex_holdings", "DIRECTS",
                   {"role": "Chairman", "is_active": True})
    graph.add_edge("person_chen_wei", "company_asian_holdings", "DIRECTS",
                   {"role": "CEO", "is_active": True})
    graph.add_edge("person_maria_garcia", "company_euro_finance", "DIRECTS",
                   {"role": "CFO", "is_active": True})
    graph.add_edge("person_ahmed_hassan", "company_diamond_trading", "DIRECTS",
                   {"role": "Managing Director", "is_active": True})
    graph.add_edge("person_sarah_johnson", "company_tech_innovations", "DIRECTS",
                   {"role": "CEO", "is_active": True})
    graph.add_edge("person_pierre_dubois", "company_real_estate_fund", "DIRECTS",
                   {"role": "Fund Manager", "is_active": True})
    graph.add_edge("person_hans_mueller", "company_automotive_parts", "DIRECTS",
                   {"role": "Director", "is_active": True})
    
    # Sanctioned entity director
    graph.add_edge("person_olga_ivanova", "company_volkov_industries", "DIRECTS",
                   {"role": "Director", "is_active": True})
    
    # Cross-directorship (red flag)
    graph.add_edge("person_john_smith", "company_volkov_industries", "DIRECTS",
                   {"role": "Non-Executive Director", "is_active": False, "end_date": "2023-01-15"})
    
    print("✅ Created director relationships")
    
    # 8. Create PEP family networks
    print("\n👨‍👩‍👧‍👦 Creating PEP family networks...")
    
    # Viktor Petrov family
    graph.add_edge("person_viktor_petrov", "person_elena_petrova", "FAMILY_MEMBER_OF",
                   {"relationship": "spouse"})
    graph.add_edge("person_viktor_petrov", "person_dmitri_petrov", "FAMILY_MEMBER_OF",
                   {"relationship": "son"})
    
    # Family members own shares
    graph.add_edge("person_elena_petrova", "company_apex_holdings", "BENEFICIAL_OWNER_OF",
                   {"ownership_percentage": 25.0, "verification_status": "verified"})
    graph.add_edge("person_dmitri_petrov", "company_meridian_capital", "BENEFICIAL_OWNER_OF",
                   {"ownership_percentage": 15.0, "verification_status": "verified"})
    graph.add_edge("person_dmitri_petrov", "company_caribbean_trust", "BENEFICIAL_OWNER_OF",
                   {"ownership_percentage": 40.0, "verification_status": "pending"})
    
    # Chen Wei family
    graph.add_edge("person_chen_wei", "company_asian_holdings", "BENEFICIAL_OWNER_OF",
                   {"ownership_percentage": 60.0, "verification_status": "verified"})
    
    print("✅ Created PEP family networks")
    
    # 9. Create transaction flows
    print("\n💸 Creating transaction flows...")
    
    # Link accounts to companies
    graph.add_edge("company_apex_holdings", "account_1", "CONTROLS", {})
    graph.add_edge("company_meridian_capital", "account_2", "CONTROLS", {})
    graph.add_edge("company_global_trade", "account_3", "CONTROLS", {})
    graph.add_edge("company_shell_1", "account_10", "CONTROLS", {})
    graph.add_edge("company_shell_2", "account_11", "CONTROLS", {})
    graph.add_edge("company_volkov_industries", "account_15", "CONTROLS", {})
    
    # Transaction chains (layering pattern)
    transaction_chains = [
        ("account_1", "account_2", 150000),
        ("account_2", "account_3", 145000),
        ("account_3", "account_10", 140000),
        ("account_10", "account_11", 135000),
        ("account_11", "account_15", 130000),  # Ends at sanctioned entity
        ("account_5", "account_6", 250000),
        ("account_6", "account_7", 245000),
        ("account_7", "account_8", 240000),
        ("account_12", "account_13", 95000),  # Just below threshold
        ("account_13", "account_14", 98000),  # Just below threshold
    ]
    
    for source, target, amount in transaction_chains:
        graph.add_edge(source, target, "TRANSACTS_WITH", {
            "frequency": random.randint(5, 25),
            "total_volume": amount,
            "currency": "USD",
            "risk_score": 0.6 if amount > 100000 else 0.4
        })
    
    print("✅ Created transaction flows")
    
    # 10. Create hidden connections to sanctioned entities
    print("\n🔗 Creating hidden connections to sanctioned entities...")
    
    # Shell companies associated with sanctioned entities
    graph.add_edge("company_shell_3", "company_volkov_industries", "ASSOCIATED_WITH",
                   {"relationship_type": "front_company", "confidence": 0.75})
    graph.add_edge("company_shell_5", "company_ivanov_trading", "ASSOCIATED_WITH",
                   {"relationship_type": "front_company", "confidence": 0.68})
    
    # Shell companies transact with legitimate businesses
    graph.add_edge("company_shell_3", "company_apex_holdings", "TRANSACTS_WITH",
                   {"frequency": 12, "total_volume": 2500000, "currency": "USD", "risk_score": 0.8})
    graph.add_edge("company_shell_5", "company_global_trade", "TRANSACTS_WITH",
                   {"frequency": 8, "total_volume": 1800000, "currency": "EUR", "risk_score": 0.75})
    
    # Correspondent banking relationships
    graph.add_edge("company_euro_finance", "company_caribbean_trust", "CORRESPONDS_WITH",
                   {"relationship_type": "correspondent_banking"})
    
    print("✅ Created hidden connections")
    
    # 11. Create additional beneficial ownership
    print("\n💼 Creating beneficial ownership structures...")
    
    graph.add_edge("person_raj_patel", "company_tech_innovations", "BENEFICIAL_OWNER_OF",
                   {"ownership_percentage": 45.0, "verification_status": "verified"})
    graph.add_edge("person_carlos_rodriguez", "company_shipping_logistics", "BENEFICIAL_OWNER_OF",
                   {"ownership_percentage": 55.0, "verification_status": "verified"})
    graph.add_edge("person_anna_kowalski", "company_food_distribution", "BENEFICIAL_OWNER_OF",
                   {"ownership_percentage": 70.0, "verification_status": "verified"})
    
    print("✅ Created beneficial ownership structures")
    
    # Save graph
    graph.save()
    
    # Print summary
    stats = graph.get_stats()
    print("\n" + "="*70)
    print("📈 LARGE DEMO DATA SUMMARY")
    print("="*70)
    print(f"Total Nodes: {stats['total_nodes']}")
    print(f"Total Edges: {stats['total_edges']}")
    print("\nNode Types:")
    for node_type, count in stats['node_types'].items():
        print(f"  - {node_type}: {count}")
    print("\nEdge Types:")
    for edge_type, count in stats['edge_types'].items():
        print(f"  - {edge_type}: {count}")
    
    print("\n" + "="*70)
    print("✅ LARGE DEMO DATA LOADED SUCCESSFULLY!")
    print("="*70)
    
    print("\n🔍 Try these investigation queries:")
    print("1. 'Are any directors of Apex Holdings connected to sanctioned entities?'")
    print("2. 'Trace the ownership chain of Apex Holdings'")
    print("3. 'Find all companies controlled by John Smith'")
    print("4. 'What are the PEP connections to Meridian Capital?'")
    print("5. 'Show transaction flows involving shell companies'")
    print("6. 'Identify circular ownership patterns'")
    print("7. 'Find all entities within 3 hops of sanctioned companies'")
    
    print("\n🚀 Start the server with: python -m backend.main")
    print("📊 View graph stats at: http://localhost:8000/graph/stats")
    print("🔎 Run investigation at: http://localhost:8000/investigate")
    print("🌐 Open frontend at: http://localhost:5173")


if __name__ == "__main__":
    seed_demo_data()
