import json

# Read the JSON file
with open('articles_1.json', 'r', encoding='utf-8') as f:
    articles = json.load(f)

# Process each article
for article in articles:
    # Parse customAttributes from string to object
    if 'customAttributes' in article and isinstance(article['customAttributes'], str):
        try:
            article['customAttributes'] = json.loads(article['customAttributes'])
        except json.JSONDecodeError:
            print(f"Warning: Could not parse customAttributes for article {article.get('id', 'unknown')}")
    
    # Parse editions from string to object
    if 'editions' in article and isinstance(article['editions'], str):
        try:
            article['editions'] = json.loads(article['editions'])
        except json.JSONDecodeError:
            print(f"Warning: Could not parse editions for article {article.get('id', 'unknown')}")

# Write the formatted JSON back to file
with open('articles_1.json', 'w', encoding='utf-8') as f:
    json.dump(articles, f, indent=2, ensure_ascii=False)

print("JSON formatting completed successfully!")
