"""Generate blog articles using Gemini AI"""
from google import genai
from config import TEXT_MODEL, GEMINI_API_KEY
import re
import json
import os

AFFILIATE_PRODS_PATH = "_data/affiliateProds.json"

client = genai.Client(api_key=GEMINI_API_KEY)

IN_ARTICLE_AD_CODE = """
<!--
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2784742237479601"
     crossorigin="anonymous"></script>
<ins class="adsbygoogle"
     style="display:block; text-align:center;"
     data-ad-layout="in-article"
     data-ad-format="fluid"
     data-ad-client="ca-pub-2784742237479601"
     data-ad-slot="7340313511"></ins>
<script>
     (adsbygoogle = window.adsbygoogle || []).push({});
</script>
-->
"""


def generate_article(title, focus_kw, permalink, semantic_kw, affiliate_links, hook_kw, search_kw):
    """Generate SEO-optimized blog article"""
    prompt = f"""
write an SEO-optimised blog on the title {title}. using the Focus keyword {focus_kw},  using LSI Keywords {semantic_kw}, also use {search_kw} for  extra search intent
use the following
Rules:
- Simple Language, a 10 year old can understand (follow title language).
- Don't write more than 3 sentences per paragraph, changes paragraph after 3 sentences
- Use "you" to address the reader
- Hook: {hook_kw}
- link other websites for external linking where relevant
- don't use H1, only Use H2 and H3, h4, h5, h6 headings 
- Use lists, tables, snippets, and other data formats
- Write more than 2000 words
- Add FAQ sections
- Write in Jekyll format article filename extension .md only
- Naturally include focused & semantic keywords
- do not add any front matter or meta data
"""
    # - also include related  affiliate links where it fits best: {affiliate_links},
    
    print("🤖 Generating article with Gemini...")
    response = client.models.generate_content(
        model=TEXT_MODEL,
        contents=prompt
    )
    
    # Remove any front matter that AI might have added
    content = remove_front_matter(response.text)
    
    # Insert in-article ads (commented out while ads disabled)
    # content = insert_ads_into_content(content)
    
    # Select a relevant affiliate product
    product = select_affiliate_product(title, focus_kw)
    
    # Add custom front matter
    article = create_custom_front_matter(title, focus_kw, permalink, product) + "\n\n" + content
    
    return article

def insert_ads_into_content(content):
    """Insert in-article ads after specific paragraphs"""
    paragraphs = content.split('\n\n')
    
    # Standard positions for long articles: after 2nd, 5th, and 8th paragraphs
    if len(paragraphs) >= 8:
        paragraphs.insert(8, IN_ARTICLE_AD_CODE)
    
    if len(paragraphs) >= 5:
        paragraphs.insert(5, IN_ARTICLE_AD_CODE)
        
    if len(paragraphs) >= 2:
        paragraphs.insert(2, IN_ARTICLE_AD_CODE)
    elif len(paragraphs) > 0:
        paragraphs.append(IN_ARTICLE_AD_CODE)
        
    return '\n\n'.join(paragraphs)

def remove_front_matter(content):
    """Remove any existing front matter from AI-generated content"""
    # Remove front matter between --- delimiters
    content = re.sub(r'^---\s*\n.*?\n---\s*\n', '', content, flags=re.DOTALL)
    
    # Remove any stray YAML-like lines at the beginning
    lines = content.split('\n')
    clean_lines = []
    skip_yaml = True
    
    for line in lines:
        # Stop skipping once we hit actual content (heading or paragraph)
        if line.strip().startswith('#') or (line.strip() and not ':' in line):
            skip_yaml = False
        
        if not skip_yaml:
            clean_lines.append(line)
        elif skip_yaml and line.strip() and ':' not in line:
            # This is actual content, not YAML
            skip_yaml = False
            clean_lines.append(line)
    
    return '\n'.join(clean_lines).strip()


def create_custom_front_matter(title, focus_kw, permalink, product=None):
    """Create properly formatted Jekyll front matter"""
    # Escape quotes in title
    escaped_title = title.replace('"', '\\"')
    
    # Generate description (you can make this dynamic)
    description = generate_description(title, focus_kw)
    escaped_description = description.replace('"', '\\"')
    
    # Extract product details if available
    afflink = product.get('afflink', '') if product else ""
    affimage = product.get('affimage', '') if product else ""
    affname = product.get('affname', '') if product else ""
    affdesc = product.get('affdesc', '') if product else ""
    currentprice = product.get('currentprice', '') if product else ""
    reviewnum = product.get('reviewnum', '') if product else ""
    brand = product.get('brand', '') if product else ""
    item = product.get('item', '') if product else ""
    specialfeature = product.get('specialfeature', '') if product else ""

    # Create front matter - NO LEADING SPACES!
    front_matter = f"""---
layout: post
title: "{escaped_title}"
description: "{escaped_description}"
keywords: "{focus_kw}"
author: ishowspeed
image: assets/images/featured_{permalink}.webp
afflink: "{afflink}"
affimage: "{affimage}"
affname: "{affname}"
affdesc: "{affdesc}"
currentprice: "{currentprice}"
reviewnum: {reviewnum if reviewnum else '""'}
brand: "{brand}"
item: "{item}"
specialfeature: "{specialfeature}"
---"""
       
    return front_matter

def _tokenize(text):
    return re.findall(r"[a-z0-9]+", (text or "").lower())

def _fallback_select_product(products, title, focus_kw):
    """Fallback selection using simple keyword overlap + review count."""
    stopwords = {
        "the", "and", "or", "of", "for", "to", "a", "an", "in", "on", "with",
        "is", "are", "was", "were", "be", "by", "from", "at", "as", "it",
        "this", "that", "these", "those", "your", "you", "their", "his", "her",
        "about", "into", "over", "after", "before", "more", "most", "best",
        "guide", "update", "news", "latest"
    }

    query_tokens = [t for t in _tokenize(f"{title} {focus_kw}") if t not in stopwords]
    if not query_tokens:
        query_tokens = _tokenize(f"{title} {focus_kw}")

    best = None
    best_score = -1

    for p in products:
        product_text = " ".join([
            str(p.get("affname", "")),
            str(p.get("affdesc", "")),
            str(p.get("brand", "")),
            str(p.get("item", "")),
            str(p.get("specialfeature", "")),
        ])
        product_tokens = set(_tokenize(product_text))
        score = sum(1 for t in query_tokens if t in product_tokens)
        reviewnum = p.get("reviewnum") or 0

        if score > best_score:
            best = p
            best_score = score
            best_reviewnum = reviewnum
        elif score == best_score and best is not None:
            if reviewnum > best_reviewnum:
                best = p
                best_reviewnum = reviewnum

    if best_score > 0:
        print(f"✅ Selected product by keyword match (score={best_score}): {best.get('affname')}")
        return best

    # No keyword overlap: pick highest review count to avoid empty card
    best = max(products, key=lambda p: p.get("reviewnum") or 0)
    print(f"✅ Selected fallback product by reviews: {best.get('affname')}")
    return best

def select_affiliate_product(title, focus_kw):
    """Select the most relevant affiliate product from _data/affiliateProds.json"""
    try:
        # Load products
        if not os.path.exists(AFFILIATE_PRODS_PATH):
            # Fallback if the path is relative to the script's directory
            script_dir = os.path.dirname(os.path.abspath(__file__))
            data_path = os.path.join(os.path.dirname(script_dir), AFFILIATE_PRODS_PATH)
            if not os.path.exists(data_path):
                print(f"⚠️ Affiliate products file not found: {AFFILIATE_PRODS_PATH}")
                return None
            AFFILIATE_DATA_PATH = data_path
        else:
            AFFILIATE_DATA_PATH = AFFILIATE_PRODS_PATH

        with open(AFFILIATE_DATA_PATH, 'r') as f:
            products = json.load(f)
        
        if not products:
            return None

        # Prepare a slim version of products for Gemini to Choose from
        product_list = []
        for i, p in enumerate(products):
            product_list.append({
                "index": i,
                "name": p.get("affname", ""),
                "desc": p.get("affdesc", ""),
                "item": p.get("item", "")
            })

        prompt = f"""
I have a blog post titled: "{title}"
Focus Keyword: "{focus_kw}"

Please select the most relevant product from this list for this article:
{json.dumps(product_list, indent=2)}

Return ONLY the index number of the best product. If none are relevant, return "none".
"""
        print("🔍 Selecting relevant affiliate product...")
        response = client.models.generate_content(
            model=TEXT_MODEL,
            contents=prompt
        )
        
        result = response.text.strip().lower()

        # Try to find a numeric index first (model sometimes returns "none" + index)
        match = re.search(r'\d+', result)
        if match:
            idx = int(match.group())
            if 0 <= idx < len(products):
                selected = products[idx]
                print(f"✅ Selected product: {selected.get('affname')}")
                return selected
        if "none" in result:
            print("ℹ️ Model returned 'none' for affiliate product. Using fallback selection.")
            return _fallback_select_product(products, title, focus_kw)

        print("⚠️ Failed to parse product selection index. Using fallback selection.")
        return _fallback_select_product(products, title, focus_kw)

    except Exception as e:
        print(f"❌ Error selecting affiliate product: {e}")
        # Final safety fallback
        try:
            with open(AFFILIATE_PRODS_PATH, 'r') as f:
                products = json.load(f)
            if products:
                return _fallback_select_product(products, title, focus_kw)
        except Exception:
            pass
        return None

def generate_description(title, focus_kw):
    """Generate SEO-optimized meta description (160 characters)"""
    prompt = f"""
Generate a compelling meta description for this blog post.

Title: {title}
Focus Keyword: {focus_kw}

Requirements:
- EXACTLY 150-160 characters (this is critical)
- Include the focus keyword naturally
- Action-oriented and engaging
- Make readers want to click
- No quotes or special characters
- Complete sentence

Return ONLY the description text, nothing else.
"""
    
    print("📝 Generating meta description...")
    response = client.models.generate_content(
        model=TEXT_MODEL,
        contents=prompt
    )
    
    description = response.text.strip()
    
    # Ensure it's under 160 characters
    if len(description) > 160:
        description = description[:157] + "..."
    
    print(f"✅ Description generated: {description} ({len(description)} chars)")
    
    return description

def generate_image_prompt(title):
    """Generate image prompt for Freepik AI"""
    
    # Remove celebrity names from title for image generation
    title_cleaned = title.replace("Cristiano Ronaldo", "professional athlete")
    title_cleaned = title_cleaned.replace("Ronaldo", "elite footballer")
    title_cleaned = title_cleaned.replace("CR7", "top athlete")
    
    prompt = f"""
create a search term to get a high-quality image  related to the blog post with the following from unsplash and pixel
Title: {title_cleaned}

Requirements:
- Professional male athlete in peak physical condition
- Athletic build, focused and determined expression
- High-quality, realistic sports/training scene
- Modern fitness environment or training facility
- NO text or words in the image


Return ONLY the image prompt, nothing else.
"""
    
    print("🎨 Generating image prompt...")
    response = client.models.generate_content(
        model=TEXT_MODEL,
        contents=prompt
    )
    
    image_prompt = response.text.strip()
    
    # Additional safety check - remove any celebrity names from generated prompt
    image_prompt = image_prompt.replace("Cristiano Ronaldo", "professional athlete")
    image_prompt = image_prompt.replace("Ronaldo", "elite footballer")
    image_prompt = image_prompt.replace("CR7", "top athlete")
    
    print(f"✅ Image prompt: {image_prompt[:100]}...")
    
    return image_prompt
