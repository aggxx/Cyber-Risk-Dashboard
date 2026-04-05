import os
import json
import requests

os.makedirs('data', exist_ok=True)

def fetch_cisa_kev():
    url = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return [v.get('cveID') for v in data.get('vulnerabilities', [])]
    except Exception as e:
        print(f"Failed to fetch CISA KEV: {e}")
        return []

def fetch_mitre_data():
    url = "https://raw.githubusercontent.com/mitre/cti/master/enterprise-attack/enterprise-attack.json"
    try:
        print("Fetching MITRE STIX JSON...")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        stix_data = response.json()
        objects = stix_data.get('objects', [])
        
        target_actors = {'APT29', 'FIN7', 'Wizard Spider', 'Lazarus Group', 'Sandworm Team'}
        actor_ids = {}
        
        # 1. Find intrusion-sets and capture targeted actors
        for obj in objects:
            if obj.get('type') == 'intrusion-set' and obj.get('name') in target_actors:
                actor_ids[obj.get('id')] = obj.get('name')
                
        # 2. Find relations where source_ref is an actor and relationship_type is 'uses'
        technique_ids_to_actor = {}
        for obj in objects:
            if obj.get('type') == 'relationship' and obj.get('relationship_type') == 'uses':
                source_ref = obj.get('source_ref')
                target_ref = obj.get('target_ref')
                
                if source_ref in actor_ids and target_ref.startswith('attack-pattern'):
                    if target_ref not in technique_ids_to_actor:
                        technique_ids_to_actor[target_ref] = set()
                    technique_ids_to_actor[target_ref].add(actor_ids[source_ref])
                    
        # 3. Find attack-patterns that match those target IDs
        actor_to_techniques = {name: set() for name in target_actors}
        for obj in objects:
            if obj.get('type') == 'attack-pattern' and obj.get('id') in technique_ids_to_actor:
                tech_name = obj.get('name')
                for actor in technique_ids_to_actor[obj.get('id')]:
                    actor_to_techniques[actor].add(tech_name)
                    
        # Clean dictionary - convert sets to lists mapping Actor Names to Technique Names
        final_mapping = {actor: sorted(list(techs)) for actor, techs in actor_to_techniques.items()}
        
        output_path = os.path.join('data', 'real_threat_trends.json')
        with open(output_path, 'w') as f:
            json.dump(final_mapping, f, indent=4)
        
        print(f"Saved threat trends to {output_path}")
        return final_mapping
        
    except Exception as e:
        print(f"Failed to fetch MITRE data: {e}")
        return {}

if __name__ == "__main__":
    kev_data = fetch_cisa_kev()
    print(f"Fetched {len(kev_data)} known exploited vulnerabilities from CISA.")
    fetch_mitre_data()
