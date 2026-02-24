import json

# Read the JSON file
with open('articles_1.json', 'r', encoding='utf-8') as f:
    articles = json.load(f)

def check_edition_has_tags(edition, kanaal_name, merk_name):
    """Check if an edition has the specified Kanaal and Merk tags"""
    has_kanaal = False
    has_merk = False
    
    if 'accessTags' in edition and 'tagCategory' in edition['accessTags']:
        for category in edition['accessTags']['tagCategory']:
            # Check for Kanaal category
            if category.get('name') == 'Kanaal':
                if 'tag' in category:
                    for tag in category['tag']:
                        if tag.get('name') == kanaal_name:
                            has_kanaal = True
                            break
            
            # Check for Merk category
            if category.get('name') == 'Merk':
                if 'tag' in category:
                    for tag in category['tag']:
                        if tag.get('name') == merk_name:
                            has_merk = True
                            break
    
    return has_kanaal and has_merk

# Find articles with Zoe + Zilveren Kruis
zoe_zilveren_kruis = []
# Find articles with Zoe + De Friesland
zoe_de_friesland = []

for article in articles:
    article_id = article.get('id', 'Unknown')
    article_name = article.get('name', 'Unknown')
    
    # Handle both formatted and unformatted editions
    editions = article.get('editions')
    if editions:
        # If editions is a string, parse it first
        if isinstance(editions, str):
            try:
                editions = json.loads(editions)
            except json.JSONDecodeError:
                print(f"Warning: Could not parse editions for article {article_id}")
                continue
        
        # Now editions is a list, iterate through it
        for edition in editions:
            # Check for Zoe + Zilveren Kruis
            if check_edition_has_tags(edition, 'Zoe', 'Zilveren Kruis'):
                if article_id not in [a['id'] for a in zoe_zilveren_kruis]:
                    zoe_zilveren_kruis.append({
                        'id': article_id,
                        'name': article_name,
                        'edition_id': edition.get('id'),
                        'edition_name': edition.get('name')
                    })
            
            # Check for Zoe + De Friesland
            if check_edition_has_tags(edition, 'Zoe', 'De Friesland'):
                if article_id not in [a['id'] for a in zoe_de_friesland]:
                    zoe_de_friesland.append({
                        'id': article_id,
                        'name': article_name,
                        'edition_id': edition.get('id'),
                        'edition_name': edition.get('name')
                    })

# Print results
print("=" * 80)
print(f"Articles with Zoe (Kanaal) + Zilveren Kruis (Merk): {len(zoe_zilveren_kruis)} found")
print("=" * 80)
for article in zoe_zilveren_kruis:
    print(f"  {article['id']} - {article['name']}")
    print(f"    Edition: {article['edition_id']} ({article['edition_name']})")
print()

print("=" * 80)
print(f"Articles with Zoe (Kanaal) + De Friesland (Merk): {len(zoe_de_friesland)} found")
print("=" * 80)
for article in zoe_de_friesland:
    print(f"  {article['id']} - {article['name']}")
    print(f"    Edition: {article['edition_id']} ({article['edition_name']})")
print()

# Export to JSON files
with open('articles_zoe_zilverenkruis.json', 'w', encoding='utf-8') as f:
    json.dump(zoe_zilveren_kruis, f, indent=2, ensure_ascii=False)

with open('articles_zoe_defriesland.json', 'w', encoding='utf-8') as f:
    json.dump(zoe_de_friesland, f, indent=2, ensure_ascii=False)

print("Results exported to:")
print("  - articles_zoe_zilverenkruis.json")
print("  - articles_zoe_defriesland.json")
